import json
import hashlib
import time
from copy import deepcopy
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.security import get_current_user, require_permission
from app.db.session import get_db
from app.services.ai.crypto import decrypt_secret, encrypt_secret
from app.services.ai.client import STUDY_RESPONSE_SCHEMA, chat_completion
from app.services.images.gemini import generate_gemini_image
from app.services.images.cloudflare import CLOUDFLARE_MODELS, generate_cloudflare_image
from app.services.ai.study_prompt import AGE_GUIDANCE
from app.services.geography.atlas import select_historical_atlas
from app.services.studies.visualizations import build_visualizations
from app.services.geography.geocoder import geocode_modern_equivalent
from app.services.geography.coverage import get_geography_coverage

router = APIRouter(prefix="/editorial", tags=["Central editorial"])
image_router = APIRouter(prefix="/admin/images", tags=["Administração de imagens"])

class ReviewPayload(BaseModel):
    decision: str = Field(pattern=r"^(approved|changes_requested|rejected|comment)$")
    comments: str | None = Field(default=None, max_length=10000)
    specialty_slug: str | None = Field(default=None, max_length=80)

class RevisionPayload(BaseModel):
    content: dict
    change_summary: str = Field(min_length=3, max_length=1000)


SUPPLEMENTARY_KEYS = ("theological_topics", "historical_interpretations", "visual_scenes", "geography")
SUPPLEMENTARY_SCHEMA = {
    "type": "object",
    "properties": {key: deepcopy(STUDY_RESPONSE_SCHEMA["properties"][key]) for key in SUPPLEMENTARY_KEYS},
    "required": list(SUPPLEMENTARY_KEYS),
    "additionalProperties": False,
}
SUPPLEMENTARY_SYSTEM = """Você é pesquisador bíblico e editor de conteúdo complementar. Receberá um estudo já produzido. Gere SOMENTE os quatro campos do esquema: temas teológicos, história da interpretação, cenas para ilustração e geografia relevante.
Não reescreva nem resuma o estudo inteiro. Use a tese e a estrutura existentes como base. Use a análise exegética e a estrutura recebidas como base. Não afirme ter consultado versículos que não estejam representados nesses dados.
Em historical_interpretations, inclua somente autores e obras que você reconhece com segurança; são sínteses, nunca citações diretas. verification_status deve ser needs_verification em todos os itens. Não invente páginas, capítulos ou localizadores: deixe locator vazio quando não souber e explique em research_note o que o revisor precisa conferir. Inclua perspectivas de épocas e tradições distintas quando realmente pertinentes; não force uma lista de autores.
Em theological_topics, apresente questões que emergem do texto e, quando houver divergência real, explique as posições sem caricaturas. Não confunda tema teológico com comentário atribuído a autor.
Em visual_scenes, produza de 2 a 5 cenas visualmente distintas, em quantidade proporcional à extensão da passagem, com referência bíblica precisa e image_brief autossuficiente. Não acrescente personagens, objetos ou ações não sustentados pelo texto. Evite violência gráfica.
Em geography, inclua apenas lugares relevantes para compreender a narrativa. Use equivalentes modernos conhecidos e diferencie localização segura de identificação tradicional ou debatida. Não invente coordenadas.
Retorne arrays vazios quando não houver conteúdo responsável. Retorne somente JSON válido."""

IMAGE_PROVIDERS = {"google_gemini": "Google Gemini Nano Banana", "cloudflare": "Cloudflare Workers AI (FLUX)"}

class ImageConfigPayload(BaseModel):
    provider: str = Field(default="google_gemini", pattern=r"^(google_gemini|cloudflare)$")
    api_key: str | None = Field(default=None, max_length=500)
    account_id: str | None = Field(default=None, max_length=64)
    model_name: str = Field(default="gemini-3.1-flash-image", min_length=3, max_length=100)
    active: bool = True
    clear_api_key: bool = False

class ImageGeneratePayload(BaseModel):
    scene_index: int = Field(ge=0, le=50)
    prompt_override: str | None = Field(default=None, max_length=6000)
    aspect_ratio: str = Field(default="16:9", pattern=r"^(1:1|3:2|2:3|3:4|4:3|4:5|5:4|9:16|16:9|21:9)$")

class MapGeneratePayload(BaseModel):
    aspect_ratio: str = Field(default="16:9", pattern=r"^(1:1|3:2|2:3|3:4|4:3|4:5|5:4|9:16|16:9|21:9)$")
    force: bool = False

def _audit(db, actor, action, entity_type, entity_id, details=None):
    db.execute(text("""
      INSERT INTO audit_logs(actor_user_id,action,entity_type,entity_id,details)
      VALUES (:actor,:action,:type,:id,CAST(:details AS jsonb))
    """), {"actor":actor,"action":action,"type":entity_type,"id":str(entity_id),"details":json.dumps(details or {},ensure_ascii=False)})

def _can_manage_editorial(user):
    return bool(set(user["roles"]) & {"reviewer","editor_admin","superadmin"})

@router.get("/queue")
def editorial_queue(status: str = "in_review", user=Depends(get_current_user), db: Session=Depends(get_db)):
    if not _can_manage_editorial(user):
        raise HTTPException(403,"Acesso restrito à equipe editorial.")
    allowed={"draft","in_review","changes_requested","published","archived","deleted","all"}
    if status not in allowed:
        raise HTTPException(422,"Filtro de status inválido.")
    rows=db.execute(text("""
      SELECT s.id,s.title,s.passage_label,s.status,s.visibility,s.created_at,s.updated_at,s.deleted_at,
             u.display_name AS author, r.version_number, r.generated_by_model
      FROM shared_studies s
      LEFT JOIN app_users u ON u.id=s.created_by
      LEFT JOIN LATERAL (SELECT version_number,generated_by_model FROM study_revisions
                         WHERE study_id=s.id ORDER BY version_number DESC LIMIT 1) r ON TRUE
      WHERE ((:status='deleted' AND s.deleted_at IS NOT NULL) OR (:status<>'deleted' AND s.deleted_at IS NULL AND (:status='all' OR s.status=:status)))
      ORDER BY CASE s.status WHEN 'in_review' THEN 0 WHEN 'changes_requested' THEN 1 ELSE 2 END,
               s.updated_at DESC LIMIT 200
    """),{"status":status}).mappings().all()
    return [dict(x) for x in rows]

@router.get("/studies/{study_id}")
def editorial_study(study_id:int,user=Depends(get_current_user),db:Session=Depends(get_db)):
    if not _can_manage_editorial(user):
        raise HTTPException(403,"Acesso restrito à equipe editorial.")
    row=db.execute(text("""
      SELECT s.id,s.title,s.passage_label,s.status,s.visibility,s.created_by,s.deleted_at,
             u.display_name AS author,r.id AS revision_id,r.version_number,r.content,
             r.generated_by_model,r.generation_metadata,r.change_summary,r.created_at AS revision_created_at
      FROM shared_studies s LEFT JOIN app_users u ON u.id=s.created_by
      LEFT JOIN LATERAL (SELECT * FROM study_revisions WHERE study_id=s.id
                         ORDER BY version_number DESC LIMIT 1) r ON TRUE
      WHERE s.id=:id
    """),{"id":study_id}).mappings().first()
    if not row: raise HTTPException(404,"Estudo não encontrado.")
    return dict(row)

@router.delete("/studies/{study_id}")
def delete_study(study_id: int, user=Depends(require_permission("studies.manage")), db: Session=Depends(get_db)):
    """Oculta o estudo e preserva todo o histórico para eventual restauração."""
    row=db.execute(text("""
      SELECT id,status,visibility,deleted_at FROM shared_studies WHERE id=:id FOR UPDATE
    """),{"id":study_id}).mappings().first()
    if not row or row["deleted_at"] is not None:
        raise HTTPException(404,"Estudo não encontrado ou já excluído.")
    # Libera a chave de cache original para que uma geração futura possa criar uma nova versão.
    replacement_key=hashlib.sha256(f"deleted-study:{study_id}:{user['id']}:{time.time_ns()}".encode()).hexdigest()
    db.execute(text("""
      UPDATE shared_studies
      SET deleted_previous_status=status, deleted_previous_visibility=visibility,
          status='archived', visibility='private', deleted_at=NOW(), deleted_by=:user,
          cache_key=:cache_key, updated_at=NOW()
      WHERE id=:id
    """),{"id":study_id,"user":user["id"],"cache_key":replacement_key})
    _audit(db,user["id"],"study.deleted","shared_study",study_id,
           {"previous_status":row["status"],"previous_visibility":row["visibility"]})
    db.commit()
    return {"study_id":study_id,"deleted":True,"recoverable":True}


@router.post("/studies/{study_id}/restore")
def restore_study(study_id:int,user=Depends(require_permission("studies.manage")),db:Session=Depends(get_db)):
    row=db.execute(text("""
      SELECT id,deleted_previous_status,deleted_previous_visibility
      FROM shared_studies WHERE id=:id AND deleted_at IS NOT NULL FOR UPDATE
    """),{"id":study_id}).mappings().first()
    if not row:
        raise HTTPException(404,"Estudo excluído não encontrado.")
    previous_status=row["deleted_previous_status"] or "draft"
    previous_visibility=row["deleted_previous_visibility"] or "private"
    db.execute(text("""
      UPDATE shared_studies SET status=:status,visibility=:visibility,
        deleted_at=NULL,deleted_by=NULL,deleted_previous_status=NULL,
        deleted_previous_visibility=NULL,updated_at=NOW()
      WHERE id=:id
    """),{"id":study_id,"status":previous_status,"visibility":previous_visibility})
    _audit(db,user["id"],"study.restored","shared_study",study_id,
           {"restored_status":previous_status,"restored_visibility":previous_visibility})
    db.commit()
    return {"study_id":study_id,"restored":True,"status":previous_status,"visibility":previous_visibility}


@router.post("/studies/{study_id}/unpublish")
def unpublish_study(study_id:int,user=Depends(require_permission("studies.manage")),db:Session=Depends(get_db)):
    row=db.execute(text("""
      SELECT id,status FROM shared_studies WHERE id=:id AND deleted_at IS NULL FOR UPDATE
    """),{"id":study_id}).mappings().first()
    if not row:
        raise HTTPException(404,"Estudo não encontrado.")
    if row["status"]!="published":
        raise HTTPException(409,"Somente estudos publicados podem ser retirados da biblioteca.")
    db.execute(text("""
      UPDATE shared_studies SET status='draft',visibility='private',
        published_by=NULL,published_at=NULL,updated_at=NOW() WHERE id=:id
    """),{"id":study_id})
    _audit(db,user["id"],"study.unpublished","shared_study",study_id)
    db.commit()
    return {"study_id":study_id,"status":"draft","visibility":"private"}


@router.put("/studies/{study_id}/revision")
def save_revision(study_id:int,payload:RevisionPayload,user=Depends(require_permission("studies.manage")),db:Session=Depends(get_db)):
    study=db.execute(text("SELECT id,status FROM shared_studies WHERE id=:id FOR UPDATE"),{"id":study_id}).mappings().first()
    if not study: raise HTTPException(404,"Estudo não encontrado.")
    if study["status"] in ("published","archived"):
        raise HTTPException(409,"Para editar, o estudo precisa estar como rascunho ou em correção.")
    version=db.execute(text("SELECT COALESCE(MAX(version_number),0)+1 FROM study_revisions WHERE study_id=:id"),{"id":study_id}).scalar_one()
    revision_id=db.execute(text("""
      INSERT INTO study_revisions(study_id,version_number,content,created_by,change_summary,generation_metadata)
      VALUES(:id,:version,CAST(:content AS jsonb),:user,:summary,'{}'::jsonb) RETURNING id
    """),{"id":study_id,"version":version,"content":json.dumps(payload.content,ensure_ascii=False),"user":user["id"],"summary":payload.change_summary}).scalar_one()
    db.execute(text("UPDATE shared_studies SET status='draft',updated_at=NOW() WHERE id=:id"),{"id":study_id})
    _audit(db,user["id"],"study.revision_saved","shared_study",study_id,{"revision_id":revision_id,"version":version})
    db.commit()
    return {"revision_id":revision_id,"version_number":version,"status":"draft"}

@router.post("/studies/{study_id}/submit")
def submit(study_id:int,user=Depends(get_current_user),db:Session=Depends(get_db)):
    row=db.execute(text("SELECT id,created_by,status FROM shared_studies WHERE id=:id FOR UPDATE"),{"id":study_id}).mappings().first()
    if not row: raise HTTPException(404,"Estudo não encontrado.")
    if row["created_by"] != user["id"] and not _can_manage_editorial(user):
        raise HTTPException(403,"Somente o autor ou a equipe editorial pode enviar o estudo.")
    if row["status"] not in ("draft","changes_requested"):
        raise HTTPException(409,"Este estudo não pode ser enviado para revisão neste estado.")
    db.execute(text("UPDATE shared_studies SET status='in_review',updated_at=NOW() WHERE id=:id"),{"id":study_id})
    _audit(db,user["id"],"study.submitted_for_review","shared_study",study_id)
    db.commit()
    return {"study_id":study_id,"status":"in_review"}

@router.post("/studies/{study_id}/review")
def review(study_id:int,payload:ReviewPayload,user=Depends(require_permission("studies.review")),db:Session=Depends(get_db)):
    study=db.execute(text("SELECT id,status,created_by FROM shared_studies WHERE id=:id"),{"id":study_id}).mappings().first()
    if not study: raise HTTPException(404,"Estudo não encontrado.")
    if study["status"]!="in_review": raise HTTPException(409,"Somente estudos em revisão podem receber parecer.")
    test_admin = user["email"].strip().lower() == "lrrebello@gmail.com" and "superadmin" in user["roles"]
    if study["created_by"]==user["id"] and not test_admin: raise HTTPException(403,"O autor não pode revisar o próprio estudo.")
    specialty_id=None
    if payload.specialty_slug:
        specialty_id=db.execute(text("SELECT id FROM reviewer_specialties WHERE slug=:slug"),{"slug":payload.specialty_slug}).scalar()
        if not specialty_id: raise HTTPException(422,"Especialidade não cadastrada.")
    if "reviewer" in user["roles"] and not set(user["roles"]) & {"editor_admin","superadmin"}:
        if not specialty_id: raise HTTPException(403,"Informe sua especialidade de revisão.")
        assigned=db.execute(text("SELECT EXISTS(SELECT 1 FROM user_specialties WHERE user_id=:u AND specialty_id=:s)"),{"u":user["id"],"s":specialty_id}).scalar_one()
        if not assigned: raise HTTPException(403,"Você não possui essa especialidade.")
    revision=db.execute(text("SELECT id FROM study_revisions WHERE study_id=:id ORDER BY version_number DESC LIMIT 1"),{"id":study_id}).scalar()
    db.execute(text("""
      INSERT INTO study_reviews(study_id,revision_id,reviewer_id,specialty_id,decision,comments)
      VALUES(:study,:revision,:reviewer,:specialty,:decision,:comments)
    """),{"study":study_id,"revision":revision,"reviewer":user["id"],"specialty":specialty_id,"decision":payload.decision,"comments":payload.comments})
    if payload.decision=="changes_requested":
        db.execute(text("UPDATE shared_studies SET status='changes_requested',updated_at=NOW() WHERE id=:id"),{"id":study_id})
    elif payload.decision=="rejected":
        db.execute(text("UPDATE shared_studies SET status='archived',updated_at=NOW() WHERE id=:id"),{"id":study_id})
    _audit(db,user["id"],f"study.review_{payload.decision}","shared_study",study_id,{"specialty":payload.specialty_slug})
    db.commit()
    return {"study_id":study_id,"decision":payload.decision}

@router.post("/studies/{study_id}/publish")
def publish(study_id:int,user=Depends(require_permission("studies.publish")),db:Session=Depends(get_db)):
    row=db.execute(text("SELECT id,status FROM shared_studies WHERE id=:id FOR UPDATE"),{"id":study_id}).mappings().first()
    if not row: raise HTTPException(404,"Estudo não encontrado.")
    test_admin = user["email"].strip().lower() == "lrrebello@gmail.com" and "superadmin" in user["roles"]
    allowed_statuses = ("in_review", "draft", "changes_requested") if test_admin else ("in_review",)
    if row["status"] not in allowed_statuses: raise HTTPException(409,"O estudo precisa estar em revisão para ser publicado.")
    revision=db.execute(text("SELECT id FROM study_revisions WHERE study_id=:id ORDER BY version_number DESC LIMIT 1"),{"id":study_id}).scalar()
    approved=db.execute(text("SELECT EXISTS(SELECT 1 FROM study_reviews WHERE study_id=:s AND revision_id=:r AND decision='approved')"),{"s":study_id,"r":revision}).scalar_one()
    if not approved and test_admin:
        db.execute(text("""
          INSERT INTO study_reviews(study_id,revision_id,reviewer_id,decision,comments)
          VALUES(:study,:revision,:reviewer,'approved','Aprovação administrativa para teste; fluxo editorial simplificado exclusivo da conta autorizada.')
        """),{"study":study_id,"revision":revision,"reviewer":user["id"]})
        approved=True
        _audit(db,user["id"],"study.test_admin_review_bypass","shared_study",study_id,{"revision_id":revision})
    if not approved: raise HTTPException(409,"É necessário um parecer de aprovação para a versão atual.")
    db.execute(text("UPDATE shared_studies SET status='published',visibility='shared',published_by=:u,published_at=NOW(),updated_at=NOW() WHERE id=:id"),{"u":user["id"],"id":study_id})
    _audit(db,user["id"],"study.published","shared_study",study_id,{"revision_id":revision})
    db.commit()
    return {"study_id":study_id,"status":"published","visibility":"shared"}

def _pack_credentials(provider: str, api_key: str, account_id: str | None) -> str:
    """Cloudflare precisa de Account ID + token; ambos ficam juntos no mesmo campo criptografado."""
    return f"{(account_id or '').strip()}|{api_key.strip()}" if provider == "cloudflare" else api_key.strip()

def _unpack_credentials(provider: str, plain: str) -> tuple[str | None, str]:
    if provider == "cloudflare":
        account, _, token = plain.partition("|")
        return account, token
    return None, plain

def _load_image_config(db: Session):
    return db.execute(text("SELECT provider_slug,model_name,active,encrypted_api_key,updated_at FROM image_provider_configs WHERE id=1")).mappings().first()

def _run_provider(provider: str, plain_credentials: str, model_name: str, prompt: str, aspect_ratio: str) -> bytes:
    account, token = _unpack_credentials(provider, plain_credentials)
    if provider == "cloudflare":
        return generate_cloudflare_image(account or "", token, model_name, prompt)
    return generate_gemini_image(token, model_name, prompt, aspect_ratio)

def _image_extension(data: bytes) -> str:
    if data[:8] == b"\x89PNG\r\n\x1a\n": return "png"
    if data[:3] == b"\xff\xd8\xff": return "jpg"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP": return "webp"
    raise RuntimeError("O provedor retornou um formato de imagem inesperado.")

@image_router.get("/config")
def image_config(user=Depends(require_permission("ai.manage")),db:Session=Depends(get_db)):
    row=_load_image_config(db)
    provider=row["provider_slug"] if row and row["provider_slug"] in IMAGE_PROVIDERS else "google_gemini"
    account_id=None
    if row and row["encrypted_api_key"] and provider=="cloudflare":
        try: account_id=_unpack_credentials(provider,decrypt_secret(row["encrypted_api_key"]))[0]
        except Exception: account_id=None
    return {"provider":provider,"provider_name":IMAGE_PROVIDERS[provider],
            "model_name":row["model_name"] if row else "gemini-3.1-flash-image",
            "account_id":account_id,"cloudflare_models":CLOUDFLARE_MODELS,
            "active":bool(row and row["active"]),"has_api_key":bool(row and row["encrypted_api_key"]),
            "updated_at":row["updated_at"] if row else None}

@image_router.put("/config")
def update_image_config(payload:ImageConfigPayload,user=Depends(require_permission("ai.manage")),db:Session=Depends(get_db)):
    old=_load_image_config(db)
    if payload.provider=="cloudflare":
        if payload.model_name not in CLOUDFLARE_MODELS: raise HTTPException(422,"Modelo Cloudflare não suportado.")
    same_provider=bool(old and old["provider_slug"]==payload.provider)
    old_account=None
    if same_provider and old["encrypted_api_key"]:
        try: old_account,old_token=_unpack_credentials(payload.provider,decrypt_secret(old["encrypted_api_key"]))
        except Exception: old_account,old_token=None,""
    else: old_token=""
    new_token=(payload.api_key or "").strip()
    if payload.clear_api_key: key=None
    elif new_token or (payload.provider=="cloudflare" and payload.account_id and old_token):
        token=new_token or old_token
        account=(payload.account_id or old_account or "").strip()
        if payload.provider=="cloudflare" and not account: raise HTTPException(422,"Informe o Account ID do Cloudflare.")
        key=encrypt_secret(_pack_credentials(payload.provider,token,account))
    elif same_provider and old and old["encrypted_api_key"]: key=old["encrypted_api_key"]
    else: key=None
    if payload.active and not key:
        raise HTTPException(422,"Informe a chave da API do provedor escolhido antes de ativar a geração (ao trocar de provedor, a chave anterior não é reaproveitada).")
    db.execute(text("""
      INSERT INTO image_provider_configs(id,provider_slug,model_name,encrypted_api_key,active,updated_by,updated_at)
      VALUES(1,:provider,:model,:key,:active,:user,NOW())
      ON CONFLICT(id) DO UPDATE SET provider_slug=EXCLUDED.provider_slug,model_name=EXCLUDED.model_name,
       encrypted_api_key=EXCLUDED.encrypted_api_key,active=EXCLUDED.active,updated_by=EXCLUDED.updated_by,updated_at=NOW()
    """),{"provider":payload.provider,"model":payload.model_name,"key":key,"active":payload.active,"user":user["id"]})
    _audit(db,user["id"],"images.provider_updated","image_provider",1,{"provider":payload.provider,"model":payload.model_name,"active":payload.active})
    db.commit()
    return {"saved":True,"active":payload.active,"has_api_key":bool(key),"provider":payload.provider}

@image_router.post("/test")
def test_image_provider(user=Depends(require_permission("ai.manage")),db:Session=Depends(get_db)):
    """Gera uma imagem simples SEM salvar, só para verificar chave, Account ID e limite. Consome uma geração."""
    config=_load_image_config(db)
    if not config or not config["encrypted_api_key"]: raise HTTPException(422,"Nenhuma chave de imagens cadastrada.")
    provider=config["provider_slug"]
    try:
        data=_run_provider(provider,decrypt_secret(config["encrypted_api_key"]),config["model_name"],
                           "A simple watercolor illustration of an olive tree on a hill at sunrise, no text, no letters.","1:1")
        _image_extension(data)
    except Exception as exc:
        raise HTTPException(502,f"Falha no teste ({IMAGE_PROVIDERS.get(provider,provider)}): {str(exc)[:900]}") from exc
    _audit(db,user["id"],"images.provider_tested","image_provider",1,{"provider":provider})
    db.commit()
    return {"ok":True,"provider":provider,"model":config["model_name"],"bytes":len(data)}


@router.post("/studies/{study_id}/supplementary/generate")
def generate_supplementary_content(study_id: int, user=Depends(get_current_user), db: Session=Depends(get_db)):
    """Gera em uma etapa posterior os comentários, cenas e dados geográficos que foram retirados da geração principal."""
    study=db.execute(text("""
      SELECT s.id,s.created_by,s.passage_label,s.theological_scope,r.id AS revision_id,r.version_number,r.content
      FROM shared_studies s
      JOIN LATERAL(SELECT id,version_number,content FROM study_revisions WHERE study_id=s.id ORDER BY version_number DESC LIMIT 1) r ON TRUE
      WHERE s.id=:id AND s.deleted_at IS NULL
    """), {"id":study_id}).mappings().first()
    if not study:
        raise HTTPException(404,"Estudo não encontrado.")
    if study["created_by"]!=user["id"] and not set(user["roles"]) & {"reviewer","editor_admin","superadmin"}:
        raise HTTPException(403,"Você não pode complementar este estudo.")
    providers=db.execute(text("SELECT * FROM ai_provider_configs WHERE is_active=TRUE ORDER BY is_primary DESC,updated_at DESC")).mappings().all()
    if not providers:
        raise HTTPException(503,"Nenhum provedor de IA ativo está configurado.")
    content=dict(study["content"] or {})
    content.setdefault("passage_label",study["passage_label"])
    compact={
        "passage":study["passage_label"],
        "title":content.get("title",""),
        "summary":content.get("summary",""),
        "structure":(content.get("structure") or [])[:8],
        "exegetical_analysis":content.get("exegetical_analysis") or {},
        "interpretive_context":content.get("interpretive_context") or {},
        "theological_scope":study.get("theological_scope") or (content.get("study_plan") if isinstance(content.get("study_plan"),dict) else {}).get("theological_scope",{}),
    }
    messages=[
        {"role":"system","content":SUPPLEMENTARY_SYSTEM},
        {"role":"user","content":json.dumps(compact,ensure_ascii=False)},
    ]
    generated=None
    last_error=None
    used_provider=None
    for candidate in providers:
        try:
            raw=chat_completion(candidate["base_url"],decrypt_secret(candidate["encrypted_api_key"]),candidate["model_name"],
                                messages,timeout=150,response_schema=SUPPLEMENTARY_SCHEMA,max_completion_tokens=2600)
            parsed=json.loads(raw.strip().removeprefix("```json").removesuffix("```").strip())
            if not isinstance(parsed,dict):
                raise RuntimeError("A IA não retornou um objeto JSON.")
            generated={key:parsed.get(key) if isinstance(parsed.get(key),list) else [] for key in SUPPLEMENTARY_KEYS}
            used_provider=candidate
            break
        except Exception as exc:
            last_error=exc
    if generated is None:
        raise HTTPException(502,f"Não foi possível gerar os complementos. Último erro: {str(last_error)[:700]}") from last_error

    # João 18–21 descreve acontecimentos concentrados em Jerusalém. Mesmo que o
    # modelo omita a localidade, não devemos deixar o mapa falhar por ausência de
    # uma informação geográfica básica; o ponto representa a cidade, não o local
    # exato da crucificação, cuja identificação topográfica é discutida.
    passage_key=str(study["passage_label"]).casefold().replace("–","-").replace("—","-")
    is_joao_passion=("joão 18" in passage_key or "joao 18" in passage_key or "john 18" in passage_key)
    if is_joao_passion and not any(str(x.get("place_name","")).casefold()=="jerusalém" for x in generated["geography"] if isinstance(x,dict)):
        generated["geography"].append({
            "place_name":"Jerusalém","modern_equivalent":"Jerusalém","modern_region":"Jerusalém",
            "reference":"João 18–19","note":"A narrativa situa o julgamento e a crucificação na região de Jerusalém. O marcador identifica a cidade, não o ponto exato do Gólgota; a localização tradicional do local da crucificação deve ser distinguida da certeza sobre a cidade.",
            "confidence":"high","identification_basis":"biblical_text","geographic_role":"narrative_setting"
        })

    for key in SUPPLEMENTARY_KEYS:
        content[key]=generated[key]
    content["visualizations"]=build_visualizations(content)
    generation_metadata=content.get("generation_metadata") if isinstance(content.get("generation_metadata"),dict) else {}
    generation_metadata["supplementary_generated"]=True
    generation_metadata["supplementary_fields"]=list(SUPPLEMENTARY_KEYS)
    content["generation_metadata"]=generation_metadata
    content["visual_generation_deferred"]=True
    next_version=int(study["version_number"] or 0)+1
    revision_id=db.execute(text("""
      INSERT INTO study_revisions(study_id,version_number,content,generated_by_model,generation_metadata,created_by,change_summary)
      VALUES(:study,:version,CAST(:content AS jsonb),:model,CAST(:metadata AS jsonb),:user,'Geração editorial complementar: teologia, interpretação, cenas e geografia')
      RETURNING id
    """),{
        "study":study_id,"version":next_version,"content":json.dumps(content,ensure_ascii=False),
        "model":f"{used_provider['display_name']} / {used_provider['model_name']}",
        "metadata":json.dumps({"stage":"editorial_supplementary_generation","provider":used_provider["provider_slug"],"model":used_provider["model_name"]},ensure_ascii=False),
        "user":user["id"]
    }).scalar_one()
    db.execute(text("UPDATE shared_studies SET status='draft',title=:title,updated_at=NOW() WHERE id=:id"),
               {"title":str(content.get("title") or study["passage_label"])[:250],"id":study_id})
    _audit(db,user["id"],"study.supplementary_generated","shared_study",study_id,
           {"revision_id":revision_id,"version":next_version,"fields":list(SUPPLEMENTARY_KEYS)})
    db.commit()

    map_result=None
    map_error=None
    try:
        map_result=generate_study_map(study_id,MapGeneratePayload(force=True),user,db)
    except HTTPException as exc:
        map_error=str(exc.detail)
    except Exception as exc:
        map_error=str(exc)[:500]
    return {
        "study_id":study_id,"revision_id":revision_id,"version_number":next_version,
        "generated_fields":{key:len(generated[key]) for key in SUPPLEMENTARY_KEYS},
        "map_generation":map_result or {"status":"not_generated","reason":map_error},
        "image_scenes_ready":len(generated["visual_scenes"]),
        "status":"draft",
    }


@image_router.post("/studies/{study_id}/generate")
def generate_scene_image(study_id:int,payload:ImageGeneratePayload,user=Depends(get_current_user),db:Session=Depends(get_db)):
    study=db.execute(text("""
      SELECT s.id,s.created_by,s.status,r.content FROM shared_studies s
      JOIN LATERAL(SELECT content FROM study_revisions WHERE study_id=s.id ORDER BY version_number DESC LIMIT 1) r ON TRUE
      WHERE s.id=:id AND s.deleted_at IS NULL
    """),{"id":study_id}).mappings().first()
    if not study: raise HTTPException(404,"Estudo não encontrado.")
    if study["created_by"]!=user["id"] and not set(user["roles"]) & {"reviewer","editor_admin","superadmin"}:
        raise HTTPException(403,"Você não pode gerar imagens para este estudo.")
    content=study["content"] or {}
    scenes=content.get("visual_scenes") or content.get("visualizations",{}).get("visual_scenes") or []
    if payload.scene_index>=len(scenes): raise HTTPException(422,"Cena não encontrada no estudo.")
    scene=scenes[payload.scene_index]
    title=str(scene.get("title") or "Cena bíblica").strip()
    reference=str(scene.get("reference") or content.get("passage_label") or "").strip()
    brief=str(scene.get("image_brief") or scene.get("image_prompt") or "").strip()
    base_description=str(scene.get("description") or "").strip()
    if not brief and not base_description and not payload.prompt_override:
        raise HTTPException(422,"Esta cena não possui descrição visual suficiente. Revise o estudo antes de gerar a imagem.")
    audience_age_group=str(content.get("audience_age_group") or "adult")
    audience_art_guidance = {
        "child": "Ilustração infantil acolhedora, formas simples e cores alegres; sem violência gráfica.",
        "youth": "Ilustração editorial contemporânea para adolescentes, expressiva e não infantilizada; sem violência gráfica.",
        "adult": "Ilustração editorial histórica para adultos, madura e detalhada, proporções humanas naturais, expressões realistas e composição sóbria; não infantil, sem aparência de livro para crianças."
    }.get(audience_age_group, "Ilustração editorial histórica madura para adultos, com proporções naturais e composição sóbria.")
    # A descrição específica da cena vem primeiro para que o modelo priorize o conteúdo bíblico,
    # em vez de obedecer a uma longa instrução genérica de estilo.
    scene_description = payload.prompt_override or (
        f"Passagem: {reference}. Cena: {title}. "
        f"Acontecimento e composição: {brief or base_description}. "
        f"Contexto adicional: {base_description if brief and base_description else ''}"
    )
    config=_load_image_config(db)
    if not config or not config["active"] or not config["encrypted_api_key"]:
        raise HTTPException(503,"O gerador de imagens ainda não foi configurado pelo administrador.")
    provider=config["provider_slug"]
    if provider=="cloudflare":
        prompt=(
          "Create a historically grounded editorial Bible-study illustration. "
          "The exact biblical action and visual details described below are the highest priority. "
          "Depict the named people doing the stated actions; preserve the described setting, objects, clothing, "
          "spatial relationships and composition. Do not replace the event with a generic biblical scene. "
          "Mature hand-drawn watercolor and ink illustration, nuanced natural expressions, accurate human proportions, "
          "rich but restrained colors, fine architectural and environmental detail, subtle paper texture. "
          "Ancient Near Eastern material culture; no modern objects, no fantasy armor, no invented symbols. "
          "No text, letters, captions, labels, borders, maps or watermarks. "
          f"Audience direction: {audience_art_guidance} "
          f"Specific scene: {scene_description}"
        )[:2000]
    else:
        prompt=(
          "Crie uma ilustração editorial histórica para estudo bíblico. A ação e os detalhes específicos descritos "
          "abaixo têm prioridade absoluta: represente as pessoas nomeadas realizando as ações indicadas e preserve "
          "o cenário, os objetos, as roupas, as relações espaciais e a composição descrita. Não substitua o episódio "
          "por uma cena bíblica genérica. Aquarela e nanquim desenhados à mão, proporções humanas naturais, "
          "expressões maduras, arquitetura e ambiente historicamente coerentes, cores ricas porém equilibradas "
          "e textura sutil de papel. Cultura material do antigo Oriente Próximo; sem objetos modernos, armaduras "
          "fantasiosas ou símbolos inventados. Sem texto, letras, legendas, rótulos, molduras, mapas ou marcas d'água. "
          f"Direção para o público: {audience_art_guidance} Cena específica: {scene_description}"
        )
    try:
        image_bytes=_run_provider(provider,decrypt_secret(config["encrypted_api_key"]),config["model_name"],prompt,payload.aspect_ratio)
        extension=_image_extension(image_bytes)
    except Exception as exc:
        raise HTTPException(502,f"Falha ao gerar imagem ({IMAGE_PROVIDERS.get(provider,provider)}): {str(exc)[:900]}") from exc
    root=Path(__file__).resolve().parents[3] / "storage" / "study-images"
    root.mkdir(parents=True,exist_ok=True)
    filename=f"study-{study_id}-scene-{payload.scene_index}-{__import__('secrets').token_hex(8)}.{extension}"
    (root/filename).write_bytes(image_bytes)
    url=f"/api/v1/library/images/{filename}"
    image_id=db.execute(text("""
      INSERT INTO study_images(study_id,scene_index,title,prompt,storage_filename,public_url,model_name,status,created_by)
      VALUES(:study,:idx,:title,:prompt,:file,:url,:model,'pending',:user) RETURNING id
    """),{"study":study_id,"idx":payload.scene_index,"title":str(scene.get("title","Cena"))[:250],"prompt":prompt,"file":filename,"url":url,"model":config["model_name"],"user":user["id"]}).scalar_one()
    _audit(db,user["id"],"study.image_generated","study_image",image_id,{"study_id":study_id,"scene_index":payload.scene_index})
    db.commit()
    return {"image_id":image_id,"study_id":study_id,"scene_index":payload.scene_index,"url":url,"status":"pending","model":config["model_name"]}

@image_router.get("/studies/{study_id}")
def list_study_images(study_id:int,user=Depends(get_current_user),db:Session=Depends(get_db)):
    row=db.execute(text("SELECT created_by,status FROM shared_studies WHERE id=:id"),{"id":study_id}).mappings().first()
    if not row: raise HTTPException(404,"Estudo não encontrado.")
    if row["created_by"]!=user["id"] and not set(user["roles"]) & {"reviewer","editor_admin","superadmin"}:
        raise HTTPException(403,"Acesso não autorizado.")
    rows=db.execute(text("SELECT id,scene_index,title,storage_filename,model_name,status,created_at FROM study_images WHERE study_id=:id ORDER BY scene_index,created_at DESC"),{"id":study_id}).mappings().all()
    return [{**dict(x), "public_url": "/api/v1/admin/images/files/" + x["storage_filename"]} for x in rows]


@image_router.get("/files/{filename}")
def get_editorial_image_file(filename: str, user=Depends(get_current_user), db: Session=Depends(get_db)):
    """Prévia autenticada para autor/equipe editorial; pendentes e rejeitadas nunca são públicas."""
    if Path(filename).name != filename:
        raise HTTPException(404, "Imagem não encontrada.")
    row=db.execute(text("""
      SELECT i.storage_filename,s.created_by AS study_owner
      FROM study_images i JOIN shared_studies s ON s.id=i.study_id
      WHERE i.storage_filename=:filename LIMIT 1
    """), {"filename":filename}).mappings().first()
    if not row:
        raise HTTPException(404, "Imagem não encontrada.")
    if row["study_owner"] != user["id"] and not set(user["roles"]) & {"reviewer","editor_admin","superadmin"}:
        raise HTTPException(403, "Acesso não autorizado.")
    image_path=Path(__file__).resolve().parents[3] / "storage" / "study-images" / row["storage_filename"]
    if not image_path.is_file():
        raise HTTPException(404, "Arquivo de imagem não encontrado no armazenamento.")
    return FileResponse(image_path, filename=row["storage_filename"], content_disposition_type="inline")

@image_router.post("/{image_id}/review")
def review_image(image_id:int,decision:str,user=Depends(require_permission("studies.review")),db:Session=Depends(get_db)):
    if decision not in ("approved","rejected"): raise HTTPException(422,"Decisão inválida.")
    row=db.execute(text("SELECT id,study_id,status,created_by FROM study_images WHERE id=:id"),{"id":image_id}).mappings().first()
    if not row: raise HTTPException(404,"Imagem não encontrada.")
    test_admin = user["email"].strip().lower() == "lrrebello@gmail.com" and "superadmin" in user["roles"]
    if row["created_by"]==user["id"] and not test_admin: raise HTTPException(403,"Quem gerou a imagem não pode revisar a própria imagem.")
    if row["status"]!="pending": raise HTTPException(409,"Somente imagens pendentes podem receber decisão editorial.")
    db.execute(text("UPDATE study_images SET status=:status,reviewed_by=:user,reviewed_at=NOW() WHERE id=:id"),{"status":decision,"user":user["id"],"id":image_id})
    _audit(db,user["id"],f"study.image_{decision}","study_image",image_id,{"study_id":row["study_id"]})
    db.commit()
    return {"image_id":image_id,"status":decision}


@image_router.post("/studies/{study_id}/maps/generate")
def generate_study_map(study_id: int, payload: MapGeneratePayload, user=Depends(get_current_user), db: Session=Depends(get_db)):
    """Gera uma proposta de mapa histórico; ela começa pendente e nunca é publicada automaticamente."""
    study=db.execute(text("""
      SELECT s.id,s.created_by,s.status,s.passage_label,r.id AS revision_id,r.content
      FROM shared_studies s
      JOIN LATERAL(SELECT id,content FROM study_revisions WHERE study_id=s.id ORDER BY version_number DESC LIMIT 1) r ON TRUE
      WHERE s.id=:id AND s.deleted_at IS NULL
    """),{"id":study_id}).mappings().first()
    if not study:
        raise HTTPException(404,"Estudo não encontrado.")
    if study["created_by"]!=user["id"] and not set(user["roles"]) & {"reviewer","editor_admin","superadmin"}:
        raise HTTPException(403,"Você não pode gerar mapas para este estudo.")
    pending=db.execute(text("SELECT id,title,model_name FROM study_maps WHERE revision_id=:revision AND status='pending' ORDER BY created_at DESC,id DESC LIMIT 1"),
                       {"revision":study["revision_id"]}).mappings().first()
    if pending and not payload.force:
        return {"map_id":pending["id"],"study_id":study_id,"title":pending["title"],"status":"pending",
                "model":pending["model_name"],"reused":True}
    if not payload.force:
        approved=db.execute(text("SELECT id,title,model_name FROM study_maps WHERE revision_id=:revision AND status='approved' ORDER BY reviewed_at DESC,id DESC LIMIT 1"),
                             {"revision":study["revision_id"]}).mappings().first()
        if approved:
            return {"map_id":approved["id"],"study_id":study_id,"title":approved["title"],"status":"approved",
                    "model":approved["model_name"],"reused":True}

    content=dict(study["content"] or {})
    content.setdefault("passage_label", study["passage_label"])
    plan=content.get("geography_map")
    visualizations=content.get("visualizations") if isinstance(content.get("visualizations"),dict) else {}
    visual_geography=visualizations.get("geography") if isinstance(visualizations.get("geography"),dict) else {}
    visual_plan = visual_geography.get("map_plan") if isinstance(visual_geography.get("map_plan"), dict) else {}
    if not visual_geography.get("points") or not visual_plan.get("event"):
        visual_geography = build_visualizations(content).get("geography", {})
        visual_plan = visual_geography.get("map_plan") if isinstance(visual_geography.get("map_plan"), dict) else {}
    if not isinstance(plan,dict) or not plan.get("event"):
        plan=visual_plan
    if not isinstance(plan,dict):
        plan={}
    title=str(plan.get("event") or content.get("title") or study["passage_label"] or "Mapa bíblico")[:240]
    map_type=str(plan.get("map_type") or "regional_context")[:40]
    atlas=select_historical_atlas(study["passage_label"],content)
    if not plan.get("event") and atlas:
        plan={"event":atlas.get("title"),"map_type":atlas.get("map_type","regional_context"),
              "route_stages":[],"alternative_routes":[],"uncertainty_note":atlas.get("confidence",""),
              "references":atlas.get("references",[])}
        title=str(atlas.get("title") or title)
        map_type=str(atlas.get("map_type") or map_type)
    stages=plan.get("route_stages") if isinstance(plan.get("route_stages"),list) else []
    alternatives=plan.get("alternative_routes") if isinstance(plan.get("alternative_routes"),list) else []
    # O evento pode ser inferido do título/referência do estudo quando a IA
    # identificou lugares em geography, mas não preencheu a descrição do mapa.
    # A existência de coordenadas resolvidas será validada mais abaixo.
    event=str(plan.get("event") or content.get("title") or study["passage_label"] or "Contexto geográfico da passagem").strip()
    safe_stages=[]
    for item in stages[:30]:
        if isinstance(item,dict) and item.get("place"):
            safe_stages.append({"place":str(item["place"])[:120],"modern_equivalent":str(item.get("modern_equivalent") or "")[:160],"modern_region":str(item.get("modern_region") or "")[:160],"reference":str(item.get("reference") or "")[:100],
                                "visit_order":item.get("visit_order") if isinstance(item.get("visit_order"),int) and not isinstance(item.get("visit_order"),bool) and item.get("visit_order") > 0 else None,
                                "confidence":str(item.get("confidence") or "disputed")[:30],"identification_basis":str(item.get("identification_basis") or "not_assessed")[:40],"geographic_role":str(item.get("geographic_role") or "narrative_setting")[:40],"note":str(item.get("note") or "")[:250]})
    safe_alternatives=[]
    for item in alternatives[:5]:
        if isinstance(item,dict) and item.get("name"):
            safe_alternatives.append({"name":str(item["name"])[:100],"description":str(item.get("description") or "")[:350],
                                      "confidence":str(item.get("confidence") or "disputed")[:30]})
    context_places=[]
    geography_items=content.get("geography") if isinstance(content.get("geography"),list) else []
    for item in geography_items[:20]:
        if isinstance(item,dict) and item.get("place_name"):
            context_places.append({"name":str(item["place_name"])[:120],"modern_equivalent":str(item.get("modern_equivalent") or "")[:160],
                                   "modern_region":str(item.get("modern_region") or "")[:160],"reference":str(item.get("reference") or "")[:100],
                                   "confidence":str(item.get("confidence") or "approximate")[:30],
                                   "identification_basis":str(item.get("identification_basis") or "not_assessed")[:40],
                                   "geographic_role":str(item.get("geographic_role") or "narrative_setting")[:40],
                                   "note":str(item.get("note") or "")[:220]})
    verified_points=visual_geography.get("points") if isinstance(visual_geography.get("points"),list) else []
    verified_locations=[]
    for point in verified_points[:30]:
        if isinstance(point,dict) and point.get("name") and point.get("latitude") is not None and point.get("longitude") is not None:
            verified_locations.append({"name":str(point["name"])[:120],"modern_name":str(point.get("modern_name") or "")[:160],
                                       "modern_region":str(point.get("modern_region") or "")[:160],
                                       "latitude":point["latitude"],"longitude":point["longitude"],
                                       "confidence":str(point.get("location_confidence") or "approximate")[:30],
                                       "identification_basis":str(point.get("identification_basis") or "not_assessed")[:40],
                                       "passage":str(point.get("passage") or "")[:100],
                                       "visit_order":point.get("visit_order") if isinstance(point.get("visit_order"),int) and not isinstance(point.get("visit_order"),bool) and point.get("visit_order") > 0 else None,
                                       "note":str(point.get("note") or "")[:300],
                                       "sources":[{"label":str(source.get("label") or "")[:180],"url":str(source.get("url") or "")[:500],"note":str(source.get("note") or "")[:250],"source_type":str(source.get("source_type") or "not_classified")[:40],"evidence_role":str(source.get("evidence_role") or "not_assessed")[:40]} for source in (point.get("sources") or [])[:5] if isinstance(source,dict) and str(source.get("url") or "").startswith("https://")]})
    # Primeiro usamos o catálogo editorial verificado. Para localidades ainda não
    # cadastradas, resolvemos apenas a equivalência moderna informada pela IA.
    # As coordenadas vêm do geocodificador, nunca do modelo; a identificação bíblica
    # continua com a confiança declarada e passa por revisão editorial.
    known_names = {str(item.get("name") or "").casefold() for item in verified_locations}
    geocoding_candidates = []
    for stage in safe_stages[:5]:
        geocoding_candidates.append({
            "name": stage.get("place"), "modern_equivalent": stage.get("modern_equivalent"),
            "modern_region": stage.get("modern_region"), "reference": stage.get("reference"),
            "confidence": stage.get("confidence"), "identification_basis": stage.get("identification_basis"),
            "note": stage.get("note"), "geographic_role": stage.get("geographic_role"), "visit_order": stage.get("visit_order"),
        })
    # geography é a fonte principal: mesmo que o modelo não monte route_stages,
    # os lugares simples identificados no estudo continuam elegíveis para o mapa.
    geocoding_candidates.extend(context_places[:5])
    seen_candidates = set()
    for candidate in geocoding_candidates:
        biblical_name = str(candidate.get("name") or "").strip()
        candidate_key = biblical_name.casefold()
        if not biblical_name or candidate_key in known_names or candidate_key in seen_candidates:
            continue
        seen_candidates.add(candidate_key)
        modern_equivalent = str(candidate.get("modern_equivalent") or "").strip()
        if not modern_equivalent or candidate.get("geographic_role") in {"historical_reference", "symbolic_reference"}:
            continue
        resolved = geocode_modern_equivalent(modern_equivalent, str(candidate.get("modern_region") or ""))
        if not resolved:
            continue
        osm_type = resolved.get("osm_type")
        osm_id = resolved.get("osm_id")
        osm_url = f"https://www.openstreetmap.org/{osm_type}/{osm_id}" if osm_type and osm_id else "https://www.openstreetmap.org/"
        ai_confidence = str(candidate.get("confidence") or "approximate").casefold()
        if ai_confidence == "symbolic":
            continue
        confidence = "disputed" if ai_confidence in {"disputed", "low", "uncertain"} else "approximate"
        verified_locations.append({
            "name": biblical_name[:120],
            "modern_name": modern_equivalent[:160],
            "modern_region": str(candidate.get("modern_region") or resolved.get("display_name") or "")[:160],
            "latitude": resolved["latitude"],
            "longitude": resolved["longitude"],
            "confidence": confidence,
            "identification_basis": str(candidate.get("identification_basis") or "regional_marker")[:40],
            "passage": str(candidate.get("reference") or study["passage_label"])[:100],
            "visit_order": candidate.get("visit_order"),
            "note": (str(candidate.get("note") or "") + " Coordenada moderna localizada por OpenStreetMap; a equivalência histórica e a precisão do marcador permanecem sujeitas à avaliação editorial.")[:300],
            "sources": [{
                "label": "OpenStreetMap — geocodificação da equivalência moderna",
                "url": osm_url,
                "note": "A fonte localiza a denominação moderna consultada; não comprova, por si só, a identificação histórica do lugar bíblico.",
                "source_type": "modern_reference",
                "evidence_role": "supports_location",
            }],
        })
        known_names.add(candidate_key)

    if not verified_locations:
        if context_places and all(item.get("geographic_role") in {"historical_reference", "symbolic_reference"} for item in context_places):
            raise HTTPException(422,"O trecho menciona lugares apenas como referências históricas ou simbólicas, sem cenário geográfico narrativo. Para evitar um mapa enganoso, mantenha essas referências no contexto textual.")
        raise HTTPException(422,"A passagem foi analisada, mas não foi possível resolver nenhuma localidade narrativa no catálogo editorial nem pela equivalência moderna. A proposta não foi criada.")
    safe_plan={"event":event[:240],"map_type":map_type,"route_stages":safe_stages,
               "alternative_routes":safe_alternatives,"context_places":context_places,"verified_locations":verified_locations,
               "uncertainty_note":str(plan.get("uncertainty_note") or "")[:500],
               "references":plan.get("references",[])[:12] if isinstance(plan.get("references"),list) else [],
               "visual_brief":str(plan.get("visual_brief") or "")[:800],
               "route_is_schematic": bool(visual_geography.get("route_is_schematic"))}

    # O mapa passa a ser renderizado em SVG pela aplicação. Nenhum modelo de imagem
    # é chamado: isso elimina inscrições inventadas e mantém nomes/referências legíveis.
    atlas_key=atlas.get("key") if atlas else None
    if not atlas_key:
        suggested=plan.get("suggested_atlas")
        if isinstance(suggested,str) and suggested in {"abraham-journey","exodus","united-monarchy","divided-kingdom","paul-first-journey"}:
            atlas_key=suggested
    # Mapas dinâmicos usam coordenadas verificadas do catálogo; não exigem atlas
    # desenhado especificamente para um personagem ou passagem.
    if not atlas_key and not verified_locations:
        raise HTTPException(422,"Ainda não há localidades com coordenadas verificadas para este acontecimento. A proposta não foi criada.")
    if atlas_key:
        safe_plan["atlas_key"]=atlas_key
    else:
        safe_plan["render_mode"]="modern_geographic"

    prompt="Mapa vetorial editorial renderizado pela aplicação; sem imagem gerada por IA."
    filename=None
    model_name="Atlas vetorial editorial"
    map_id=db.execute(text("""
      INSERT INTO study_maps(study_id,revision_id,title,event_description,map_type,map_plan,prompt,storage_filename,model_name,status,created_by)
      VALUES(:study,:revision,:title,:event,:type,CAST(:plan AS jsonb),:prompt,:file,:model,'pending',:user) RETURNING id
    """),{"study":study_id,"revision":study["revision_id"],"title":title,"event":event,"type":map_type,"plan":json.dumps(safe_plan,ensure_ascii=False),
          "prompt":prompt,"file":filename,"model":model_name,"user":user["id"]}).scalar_one()
    _audit(db,user["id"],"study.map_generated","study_map",map_id,{"study_id":study_id,"map_type":map_type})
    db.commit()
    return {"map_id":map_id,"study_id":study_id,"title":title,"status":"pending","model":model_name,"render_mode":safe_plan.get("render_mode", "historical_atlas" if atlas_key else "modern_geographic")}


@image_router.get("/studies/{study_id}/maps")
def list_study_maps(study_id:int,user=Depends(get_current_user),db:Session=Depends(get_db)):
    row=db.execute(text("""SELECT s.created_by,r.id AS revision_id FROM shared_studies s LEFT JOIN LATERAL(SELECT id FROM study_revisions WHERE study_id=s.id ORDER BY version_number DESC LIMIT 1) r ON TRUE WHERE s.id=:id"""),{"id":study_id}).mappings().first()
    if not row:
        raise HTTPException(404,"Estudo não encontrado.")
    if row["created_by"]!=user["id"] and not set(user["roles"]) & {"reviewer","editor_admin","superadmin"}:
        raise HTTPException(403,"Acesso não autorizado.")
    rows=db.execute(text("""
      SELECT id,title,event_description,map_type,map_plan,model_name,status,storage_filename,created_at,created_by
      FROM study_maps WHERE study_id=:id AND revision_id=:revision ORDER BY created_at DESC,id DESC
    """),{"id":study_id,"revision":row["revision_id"]}).mappings().all()
    return [{**dict(row),"public_url":f"/api/v1/admin/images/maps/{row['id']}/file"} for row in rows]


@image_router.get("/maps/{map_id}/file")
def get_editorial_map_file(map_id:int,user=Depends(get_current_user),db:Session=Depends(get_db)):
    row=db.execute(text("""
      SELECT m.storage_filename,s.created_by AS study_owner
      FROM study_maps m JOIN shared_studies s ON s.id=m.study_id WHERE m.id=:id
    """),{"id":map_id}).mappings().first()
    if not row:
        raise HTTPException(404,"Mapa não encontrado.")
    if row["study_owner"]!=user["id"] and not set(user["roles"]) & {"reviewer","editor_admin","superadmin"}:
        raise HTTPException(403,"Acesso não autorizado.")
    path=Path(__file__).resolve().parents[3] / "storage" / "study-images" / row["storage_filename"]
    if not path.is_file():
        raise HTTPException(404,"Arquivo do mapa não encontrado.")
    return FileResponse(path,filename=row["storage_filename"],content_disposition_type="inline")


@image_router.post("/maps/{map_id}/review")
def review_study_map(map_id:int,decision:str,user=Depends(require_permission("studies.review")),db:Session=Depends(get_db)):
    if decision not in ("approved","rejected"):
        raise HTTPException(422,"Decisão inválida.")
    row=db.execute(text("""SELECT m.id,m.study_id,m.status,m.created_by,m.revision_id,r.id AS current_revision_id FROM study_maps m JOIN LATERAL(SELECT id FROM study_revisions WHERE study_id=m.study_id ORDER BY version_number DESC LIMIT 1) r ON TRUE WHERE m.id=:id"""),{"id":map_id}).mappings().first()
    if not row:
        raise HTTPException(404,"Mapa não encontrado.")
    test_admin=user["email"].strip().lower()=="lrrebello@gmail.com" and "superadmin" in user["roles"]
    if row["created_by"]==user["id"] and not test_admin:
        raise HTTPException(403,"Quem gerou o mapa não pode revisar o próprio mapa.")
    if row["revision_id"]!=row["current_revision_id"]:
        raise HTTPException(409,"Este mapa pertence a uma versão anterior do estudo. Gere uma nova proposta para a revisão atual.")
    if row["status"]!="pending":
        raise HTTPException(409,"Somente mapas pendentes podem receber decisão editorial.")
    db.execute(text("UPDATE study_maps SET status=:status,reviewed_by=:user,reviewed_at=NOW() WHERE id=:id"),
               {"status":decision,"user":user["id"],"id":map_id})
    _audit(db,user["id"],f"study.map_{decision}","study_map",map_id,{"study_id":row["study_id"]})
    db.commit()
    return {"map_id":map_id,"status":decision}


@router.get("/geography/coverage")
def geography_coverage(user=Depends(get_current_user)):
    if not _can_manage_editorial(user):
        raise HTTPException(403,"Acesso restrito à equipe editorial.")
    return get_geography_coverage()
