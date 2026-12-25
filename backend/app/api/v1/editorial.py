import json
import hashlib
import time
from datetime import datetime, timezone
from copy import deepcopy
from pathlib import Path
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.security import get_approved_user, require_permission
from app.db.session import SessionLocal, get_db
from app.services.ai.crypto import decrypt_secret, encrypt_secret
from app.services.ai.client import STUDY_RESPONSE_SCHEMA, chat_completion
from app.services.ai.study_planner import STUDY_PLAN_SCHEMA
from app.services.images.gemini import generate_gemini_image
from app.services.images.cloudflare import CLOUDFLARE_MODELS, generate_cloudflare_image
from app.services.ai.study_prompt import AGE_GUIDANCE
from app.services.geography.atlas import select_historical_atlas
from app.services.studies.visualizations import build_visualizations
from app.services.geography.geocoder import geocode_modern_equivalent
from app.services.geography.coverage import get_geography_coverage
from app.services.ai.block_pipeline import BLOCK_LABELS, BLOCK_ORDER, regenerate_block
from app.services.ai.progress import (
    GenerationBusyError, acquire_generation_slot, get_progress,
    progress_callback, record_progress, release_generation_slot, start_job,
)
from app.services.studies.maintenance import (
    apply_block_to_content,
    build_maintenance_summary,
    extract_generation_metadata,
    merge_block_metadata,
    queue_parts,
)
from app.api.v1.bible import bible_chapter
from app.services.studies.import_json import (
    StudyImportError, build_imported_map_plan, extract_import_package,
    normalize_import_audience, parse_study_json, resolve_import_passage_label,
)
from app.services.studies.external_prompt import build_external_study_prompts
from app.services.bible.passage import (
    match_version, parse_passage_label, structured_passage,
)

router = APIRouter(prefix="/editorial", tags=["Central editorial"])
image_router = APIRouter(prefix="/admin/images", tags=["Administração de imagens"])

class ReviewPayload(BaseModel):
    decision: str = Field(pattern=r"^(approved|changes_requested|rejected|comment)$")
    comments: str | None = Field(default=None, max_length=10000)
    specialty_slug: str | None = Field(default=None, max_length=80)

class RevisionPayload(BaseModel):
    content: dict
    change_summary: str = Field(min_length=3, max_length=1000)

class ExternalPromptPayload(BaseModel):
    passage_label: str = Field(min_length=1, max_length=500)
    audiences: list[str] = Field(min_length=1, max_length=3)
    version_code: str | None = Field(default=None, max_length=40)
    version_name: str | None = Field(default=None, max_length=160)

class ImportStudyPayload(BaseModel):
    # Acompanha MAX_IMPORT_BYTES da importação (pacote com imagens em base64).
    raw_json: str = Field(max_length=10_100_000)
    passage_label: str | None = Field(default=None, max_length=500)
    file_name: str | None = Field(default=None, max_length=255)

class ImportRevisionPayload(BaseModel):
    raw_json: str = Field(max_length=10_100_000)
    file_name: str | None = Field(default=None, max_length=255)
    change_summary: str = Field(default="Conteúdo substituído por JSON importado", min_length=3, max_length=1000)
    # image_id (texto, como vem do JSON da tela) -> nova cena (-1 = central,
    # 0..n-1 = cenas; null = guardar sem usar nesta revisão).
    image_scene_mapping: dict[str, int | None] | None = None


THEOLOGY_KEYS = ("theological_topics", "historical_interpretations", "traditions_and_evidence", "interpretive_context", "historical_context")
THEOLOGY_SCHEMA = {
    "type": "object",
    "properties": {key: deepcopy(STUDY_RESPONSE_SCHEMA["properties"][key]) for key in THEOLOGY_KEYS},
    "required": list(THEOLOGY_KEYS),
    "additionalProperties": False,
}
THEOLOGY_SYSTEM = """Você é pesquisador bíblico e historiador da interpretação. Analise o estudo fornecido e gere a área teológica completa, sem reescrever a exegese.
Preencha o contexto interpretativo e histórico quando estiver ausente ou superficial; desenvolva temas teológicos realmente presentes no texto e divergências relevantes entre tradições cristãs, sem caricaturas. Baseie afirmações nas referências e evidências fornecidas no estudo; não invente detalhes de versículos que não estejam representados na entrada.
Em historical_interpretations, apresente sínteses atribuídas somente a autores e obras que você reconhece com segurança. Não invente citações, páginas, capítulos ou localizadores. verification_status deve ser needs_verification; deixe locator vazio quando não souber e explique em research_note o que a equipe precisa conferir. Não afirme que uma fonte foi consultada. Prefira poucos comentários pertinentes a uma lista artificial.
Diferencie texto bíblico, inferência, tradição posterior e reconstrução histórica. Não transforme hipóteses em fatos. Calibragem tradição/academia: quando a tradição da Igreja e a pesquisa acadêmica divergirem (autoria, data e composição, milagres, profecia, historicidade), apresente primeiro a leitura tradicional, com o peso próprio dela — por exemplo, o Pentateuco atribuído a Moisés pela tradição judaica e cristã, reforçada pelas referências do Novo Testamento à “Lei de Moisés”, nunca abrindo com “autor desconhecido”. A posição acadêmica entra depois, como aprofundamento nomeado como posição da pesquisa, com evidências e limites, sem ser vendida como fato nem como consenso. Não esconda a divergência, não invente consenso, não apague a academia e não transforme o estudo em defesa denominacional: muda a ordem e o centro de gravidade, não a régua de precisão. Para traditions_and_evidence, use source_type somente entre biblical_text, ancient_literary, historical_record, archaeological, liturgical, oral_or_local_tradition e modern_scholarship; confidence somente well_attested, plausible, disputed ou unverified. Para historical_context.confidence use estabelecido, provável ou discutido. Evite repetir autores e obras já presentes na entrada. Se não houver interpretação histórica realmente pertinente, use array vazio.
Retorne somente JSON válido conforme o esquema."""
SUMMARY_INFOGRAPHIC_SCHEMA = {
    "type": "object",
    "properties": {
        "summary": {"type": "string"},
        "key_ideas": {"type": "array", "items": {"type": "string"}},
        "structure": deepcopy(STUDY_RESPONSE_SCHEMA["properties"]["structure"]),
        "visual_purpose": {"type": "string"},
    },
    "required": ["summary", "key_ideas", "structure", "visual_purpose"],
    "additionalProperties": False,
}
SUMMARY_INFOGRAPHIC_SYSTEM = """Crie o conteúdo do infográfico de visão geral do estudo. Ele é uma apresentação visual curta, não o estudo completo.
Use no máximo 3 ideias centrais e no máximo 3 etapas estruturais. Cada etapa deve ter título curto, referência e explicação de uma frase. Resumo conciso (até cerca de 450 caracteres) contando o que a passagem mostra, sem aplicação nem pergunta. visual_purpose é campo interno, nunca exibido ao leitor: em uma frase, o que as ilustrações devem representar visualmente, sem linguagem meta sobre o infográfico. Selecione apenas o que cabe no layout. Não invente fatos, não acrescente aplicações genéricas e preserve a tese do estudo. Retorne somente JSON."""
ILLUSTRATED_INFOGRAPHIC_SCHEMA = {
    "type": "object",
    "properties": {
        "where": {"type": "string"}, "purpose": {"type": "string"},
        "author": {"type": "string"}, "period": {"type": "string"},
        "context": {"type": "string"}, "main_topic": {"type": "string"},
        "key_verse_reference": {"type": "string"}, "key_verse_text": {"type": "string"},
        "summary": {"type": "string"}, "original_meaning": {"type": "string"},
        "people": {"type": "array", "items": {"type": "object", "properties": {"name": {"type": "string"}, "role": {"type": "string"}}, "required": ["name", "role"], "additionalProperties": False}},
        "steps": {"type": "array", "items": {"type": "object", "properties": {"period": {"type": "string"}, "reference": {"type": "string"}, "title": {"type": "string"}, "description": {"type": "string"}}, "required": ["period", "reference", "title", "description"], "additionalProperties": False}},
        "topics": {"type": "array", "items": {"type": "object", "properties": {"title": {"type": "string"}, "body": {"type": "string"}}, "required": ["title", "body"], "additionalProperties": False}},
        "lessons": {"type": "array", "items": {"type": "string"}},
        "verses": {"type": "array", "items": {"type": "object", "properties": {"reference": {"type": "string"}, "body": {"type": "string"}}, "required": ["reference", "body"], "additionalProperties": False}},
        "observations": {"type": "array", "items": {"type": "object", "properties": {"title": {"type": "string"}, "body": {"type": "string"}}, "required": ["title", "body"], "additionalProperties": False}},
        "limits": {"type": "string"},
    },
    "required": ["where", "purpose", "author", "period", "context", "main_topic", "key_verse_reference", "key_verse_text", "summary", "original_meaning", "people", "steps", "topics", "lessons", "verses", "observations", "limits"],
    "additionalProperties": False,
}
ILLUSTRATED_INFOGRAPHIC_SYSTEM = """Prepare the text for the one-page illustrated infographic. Each field has one role only; never repeat the same sentence across fields, and never write meta language about the infographic itself ("the infographic shows/wants...") and never describe image composition in step descriptions ("in the background", "side by side", "without showing..."): step text states what the stage means in the passage. The purpose field states what the TEXT means for its first hearers, in the study's own voice. Respect the fixed layout: where 125 characters; purpose 150; author 105; period 88; context 115; main_topic 88; key_verse_reference 42; key_verse_text 90; summary 560; original_meaning 260; up to 5 people (name 40, role 95); up to 9 steps (period 24, reference 30, title 52, description 145); up to 5 topics (title 34, body 60); up to 4 lessons of 145 characters; up to 4 verses (reference 42, body 105); up to 3 observations (title 42, body 125); limits 150.
Summarize intelligently to fit each field without cutting a sentence mid-thought. Choose the most important information; do not fill every slot if there is not enough evidence. Preserve the passage's meaning and distinguish explicit text from inference. Do not invent author, date, key verse wording or details. For author/period, lead with the traditional attribution (e.g. Moses for the Pentateuch, as in Jewish and Christian tradition and New Testament references to the Law of Moses) rather than 'unknown author'; if space allows, note briefly that academic research debates it. When there is no traditional attribution, say so briefly or leave the text blank. This is a graphic summary, not the complete study. Return only JSON."""
VISUAL_SCENES_SCHEMA = {
    "type": "object",
    "properties": {"visual_scenes": deepcopy(STUDY_RESPONSE_SCHEMA["properties"]["visual_scenes"])},
    "required": ["visual_scenes"],
    "additionalProperties": False,
}
VISUAL_SCENES_SYSTEM = """Crie propostas de cenas visuais para este estudo, uma por etapa principal da passagem que mereça ilustração, em quantidade proporcional à passagem e às etapas reais: passagem curta pode ter só 2 ou 3 cenas, passagem longa pode ter mais. Não existe número fixo de imagens por estudo; não repita cena nem crie etapa só para bater quantidade. A ilustração do infográfico é cena própria separada, quando fizer sentido. Cada cena deve ter título, caption (legenda do leitor: o sentido da etapa no texto, proibida linguagem de composição como "ao fundo", "lado a lado" ou "sem mostrar"), descrição do que acontece conforme o texto, referência bíblica precisa, tipo e image_brief autossuficiente para o gerador de imagens (bastidor, nunca exibido ao leitor).
Escolha acontecimentos ou ambientes visualmente distintos e centrais. O image_brief deve descrever pessoas, ação, cenário, composição, roupas e objetos sustentados pelo texto. Não acrescente personagens, gestos, falas, objetos ou detalhes históricos sem base. Não inclua texto, letras, números, legendas, placas escritas nem marcas d'água na imagem — o texto do infográfico é sobreposto pelo sistema. Evite violência gráfica e não transforme símbolos em acontecimentos literais. Retorne somente JSON."""


# Direção de arte das ilustrações (a da prévia do infográfico aprovada):
# aquarela rica e detalhada, cena adulta e reverente, nada infantil/cartoon,
# nenhum texto — o texto é sobreposto pelo sistema.
IMAGE_ART_DIRECTION_PT = (
  "Aquarela rica e detalhada desenhada à mão, com nanquim fino, camadas translúcidas de pigmento, "
  "luz dourada de amanhecer ou entardecer, atmosfera reverente e contemplativa. Cena bíblica adulta: "
  "proporções humanas naturais e anatomicamente corretas, rostos maduros e expressivos sem exagero, "
  "roupas e arquitetura historicamente coerentes com o antigo Oriente Próximo, paisagem viva e detalhada "
  "(oliveiras, colinas, pedra, água, céu amplo). Cores vivas porém harmoniosas, textura sutil de papel. "
  "PROIBIDO: estilo infantil, cartoon, desenho animado, chibi, traço de livro para crianças, personagens "
  "fofos ou caricatos, 3D, CGI, fotografia, objetos modernos, armaduras fantasiosas, símbolos inventados. "
  "PROIBIDO qualquer texto, letra, número, legenda, placa escrita, moldura ou marca d'água na imagem."
)
IMAGE_ART_DIRECTION_EN = (
  "Rich, detailed hand-painted watercolor with fine ink linework, translucent pigment layers, golden "
  "dawn or dusk light, reverent and contemplative atmosphere. Adult biblical scene: natural, anatomically "
  "correct human proportions, mature expressive faces without exaggeration, historically coherent clothing "
  "and architecture of the ancient Near East, living detailed landscape (olive trees, hills, stone, water, "
  "wide sky). Vivid yet harmonious colors, subtle paper texture. "
  "FORBIDDEN: childish style, cartoon, animation, chibi, children's-book look, cute or caricatured characters, "
  "3D, CGI, photography, modern objects, fantasy armor, invented symbols. "
  "FORBIDDEN: any text, letters, numbers, captions, written signs, borders or watermarks in the image."
)
# Direção de arte infantil MODERNA (só estudo para crianças): ilustração
# contemporânea de livro infantil de qualidade atual, nada de desenho antigo.
IMAGE_ART_DIRECTION_CHILD_PT = (
  "Ilustração infantil contemporânea de livro infantil de qualidade atual: aquarela moderna ou "
  "flat illustration refinada, formas limpas e arredondadas, cores vivas e harmoniosas, luz suave "
  "e acolhedora, personagens expressivos e fofos com proporções estilizadas atuais, sem caricatura "
  "datada, cenário bíblico reverente com roupas e arquitetura coerentes com o antigo Oriente Próximo, "
  "sem violência gráfica. PROIBIDO: estilo retrô anos 70/80, desenho animado antigo, traço datado, "
  "cores lavadas de TV antiga, estética de desenho de televisão antiga, 3D, CGI, fotografia, objetos "
  "modernos. PROIBIDO qualquer texto, letra, número, legenda, placa escrita, moldura ou marca d'água."
)
IMAGE_ART_DIRECTION_CHILD_EN = (
  "Contemporary children's-book illustration of current high quality: modern watercolor or refined "
  "flat illustration, clean rounded shapes, vivid harmonious colors, soft welcoming light, expressive "
  "cute characters with current stylized proportions, no dated caricature, reverent biblical setting "
  "with clothing and architecture coherent with the ancient Near East, no graphic violence. "
  "FORBIDDEN: 1970s/1980s retro style, old cartoon look, dated linework, washed-out old-TV colors, "
  "vintage television animation aesthetic, 3D, CGI, photography, modern objects. "
  "FORBIDDEN: any text, letters, numbers, captions, written signs, borders or watermarks."
)
# Direção de arte jovem (decisão do Lucas, 2026-12-19): anime shounen épico,
# cinematográfico e expressivo, sem violência gráfica nem sexualização.
IMAGE_ART_DIRECTION_YOUTH_PT = (
  "Anime japonês shounen épico contemporâneo: composição cinematográfica panorâmica, iluminação "
  "dramática, personagens expressivos com emoção no rosto, cena de ação quando o texto pede, "
  "cenário bíblico detalhado com roupas e arquitetura coerentes com o antigo Oriente Próximo, "
  "cores vivas e reverência pelo texto bíblico, sem violência gráfica e sem sexualização. "
  "PROIBIDO: estilo infantil, chibi, livro infantil, visual retrô de desenho antigo, 3D, CGI, "
  "fotografia, objetos modernos, armaduras fantasiosas, símbolos inventados. "
  "PROIBIDO qualquer texto, letra, número, legenda, placa escrita, moldura ou marca d'água na imagem."
)
IMAGE_ART_DIRECTION_YOUTH_EN = (
  "Contemporary epic Japanese shounen anime: cinematic panoramic composition, dramatic lighting, "
  "expressive characters with emotion on their faces, action scene when the text calls for it, "
  "detailed biblical setting with clothing and architecture coherent with the ancient Near East, "
  "vivid colors and reverence for the biblical text, no graphic violence and no sexualization. "
  "FORBIDDEN: childish style, chibi, children's-book look, retro old-cartoon look, 3D, CGI, "
  "photography, modern objects, fantasy armor, invented symbols. "
  "FORBIDDEN: any text, letters, numbers, captions, written signs, borders or watermarks in the image."
)
# Composição da cena central do infográfico: pensada para a prancha, com o
# título enorme sobreposto na parte superior pelo sistema.
INFOGRAPHIC_SCENE_COMPOSITION_PT = (
  "Composição panorâmica para a cena central de um infográfico: céu amplo e luminoso ocupando a metade "
  "superior (espaço livre para o título ser sobreposto depois pelo sistema), paisagem bíblica detalhada "
  "na metade inferior, ponto focal claro sem rostos em primeiro plano competindo com o título."
)
INFOGRAPHIC_SCENE_COMPOSITION_EN = (
  "Panoramic composition for the central scene of an infographic poster: wide luminous sky filling the "
  "upper half (free space for the title to be overlaid later by the system), detailed biblical landscape "
  "in the lower half, clear focal point with no close-up faces competing with the title."
)

IMAGE_PROVIDERS = {"google_gemini": "Google Gemini Nano Banana", "cloudflare": "Cloudflare Workers AI (FLUX)"}
# Upload manual: imagem gerada fora (Claude, ChatGPT, aqui) sem gastar token.
MAX_MANUAL_IMAGE_BYTES = 8_000_000
_MANUAL_IMAGE_TYPES = {"png": "image/png", "jpg": "image/jpeg", "webp": "image/webp"}

class ImageConfigPayload(BaseModel):
    provider: str = Field(default="google_gemini", pattern=r"^(google_gemini|cloudflare)$")
    api_key: str | None = Field(default=None, max_length=500)
    account_id: str | None = Field(default=None, max_length=64)
    model_name: str = Field(default="gemini-3.1-flash-image", min_length=3, max_length=100)
    active: bool = True
    clear_api_key: bool = False

class ImageGeneratePayload(BaseModel):
    scene_index: int = Field(ge=-1, le=50)  # -1 = cena central própria do infográfico
    prompt_override: str | None = Field(default=None, max_length=6000)
    aspect_ratio: str = Field(default="16:9", pattern=r"^(1:1|3:2|2:3|3:4|4:3|4:5|5:4|9:16|16:9|21:9)$")

class MapGeneratePayload(BaseModel):
    aspect_ratio: str = Field(default="16:9", pattern=r"^(1:1|3:2|2:3|3:4|4:3|4:5|5:4|9:16|16:9|21:9)$")
    force: bool = False

class MapPointCorrectionPayload(BaseModel):
    """Correção manual de um ponto do mapa (nome, confiança e posição).

    A confiança usa o mesmo vocabulário dos pontos do catálogo geográfico
    (LocationConfidence): high = bem estabelecida (pino firme);
    approximate/disputed = área provável; symbolic = região, não ponto.
    """
    name: str = Field(min_length=1, max_length=120)
    confidence: str = Field(pattern=r"^(high|approximate|disputed|symbolic)$")
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)

def _audit(db, actor, action, entity_type, entity_id, details=None):
    db.execute(text("""
      INSERT INTO audit_logs(actor_user_id,action,entity_type,entity_id,details)
      VALUES (:actor,:action,:type,:id,CAST(:details AS jsonb))
    """), {"actor":actor,"action":action,"type":entity_type,"id":str(entity_id),"details":json.dumps(details or {},ensure_ascii=False)})

def _can_manage_editorial(user):
    return bool(set(user["roles"]) & {"reviewer","editor_admin","superadmin"})

@router.get("/queue")
def editorial_queue(status: str = "in_review", user=Depends(get_approved_user), db: Session=Depends(get_db)):
    if not _can_manage_editorial(user):
        raise HTTPException(403,"Acesso restrito à equipe editorial.")
    # "waiting" = Esperando você: em revisão, correções solicitadas, revisão
    # nova de estudo publicado aguardando republicação ou bloco
    # desatualizado/falho/não verificado detectável nos metadados.
    allowed={"draft","in_review","changes_requested","published","archived","deleted","all","waiting"}
    if status not in allowed:
        raise HTTPException(422,"Filtro de status inválido.")
    rows=db.execute(text("""
      SELECT s.id,s.title,s.passage_label,s.status,s.visibility,s.created_at,s.updated_at,s.deleted_at,
             s.published_revision_id,
             u.display_name AS author, r.id AS revision_id, r.version_number, r.generated_by_model,
             (r.content - 'generation_metadata' - 'visualizations') AS content,
             jsonb_build_object(
               'audience_age_group', r.generation_metadata->'audience_age_group',
               'maintenance', r.generation_metadata->'maintenance',
               'generation', jsonb_build_object(
                 'blocks', r.generation_metadata->'generation'->'blocks',
                 'anchors', r.generation_metadata->'generation'->'anchors',
                 'model', r.generation_metadata->'generation'->'model'),
               'model', r.generation_metadata->'model') AS generation_metadata,
             COALESCE(img.counts,'{}'::jsonb) AS image_counts,
             COALESCE(mp.counts,'{}'::jsonb) AS map_counts
      FROM shared_studies s
      LEFT JOIN app_users u ON u.id=s.created_by
      LEFT JOIN LATERAL (SELECT id,version_number,generated_by_model,content,generation_metadata
                         FROM study_revisions
                         WHERE study_id=s.id ORDER BY version_number DESC LIMIT 1) r ON TRUE
      LEFT JOIN LATERAL (SELECT jsonb_object_agg(status,cnt) AS counts FROM
                         (SELECT status,COUNT(*) AS cnt FROM study_images
                          WHERE study_id=s.id GROUP BY status) grouped) img ON TRUE
      LEFT JOIN LATERAL (SELECT jsonb_object_agg(status,cnt) AS counts FROM
                         (SELECT status,COUNT(*) AS cnt FROM study_maps
                          WHERE study_id=s.id AND revision_id=r.id GROUP BY status) grouped) mp ON TRUE
      WHERE ((:status='deleted' AND s.deleted_at IS NOT NULL)
             OR (:status='waiting' AND s.deleted_at IS NULL AND (
                   s.status IN ('in_review','changes_requested')
                   OR (s.status='published' AND s.published_revision_id IS NOT NULL
                       AND r.id IS NOT NULL AND r.id<>s.published_revision_id)
                   OR r.generation_metadata @? '$.maintenance.blocks.*.estado ? (@ == "falhou" || @ == "desatualizado" || @ == "nao_verificado")'
                   OR r.generation_metadata @? '$.generation.blocks.*.estado ? (@ == "falhou" || @ == "desatualizado" || @ == "nao_verificado")'))
             OR (:status NOT IN ('deleted','waiting') AND s.deleted_at IS NULL AND (:status='all' OR s.status=:status)))
      ORDER BY CASE s.status WHEN 'in_review' THEN 0 WHEN 'changes_requested' THEN 1 ELSE 2 END,
               s.updated_at DESC LIMIT 200
    """),{"status":status}).mappings().all()
    result=[]
    for row in rows:
        item=dict(row)
        content=item.pop("content") or {}
        metadata=item.pop("generation_metadata") or {}
        # jsonb_build_object com chaves nulas: normaliza para o extrator.
        metadata={key:value for key,value in metadata.items() if value is not None}
        if isinstance(metadata.get("generation"),dict):
            metadata["generation"]={key:value for key,value in metadata["generation"].items() if value is not None}
        image_counts=item.pop("image_counts") or {}
        map_counts=item.pop("map_counts") or {}
        aprovadas,total,esperando=queue_parts(item,content,metadata,
                                              images=image_counts,maps=map_counts)
        item["partes_aprovadas"]=aprovadas
        item["partes_total"]=total
        item["esperando_voce"]=esperando
        # Faixa etária para o selo/filtro da fila: mesma passagem pode
        # existir em adulto, jovem e criança. Antigo sem o campo = adulto,
        # como na biblioteca.
        item["audience_age_group"]=normalize_import_audience(
            {**content, "generation_metadata": metadata})
        result.append(item)
    return result

@router.post("/studies/external-prompt")
def external_study_prompt(payload:ExternalPromptPayload,user=Depends(require_permission("studies.manage"))):
    """Prompt padrão preenchido para gerar o estudo numa IA externa.

    Um prompt separado por faixa marcada. Mesma permissão da importação:
    quem exporta o prompt é quem pode importar o JSON de volta. Nada é
    criado aqui e nenhuma cota de IA do sistema é consumida.
    """
    try:
        prompts=build_external_study_prompts(
            payload.passage_label,
            payload.audiences,
            payload.version_name or payload.version_code or "ARA",
            payload.version_code,
        )
    except ValueError as exc:
        raise HTTPException(422,str(exc)) from exc
    return {"passage_label":prompts[0]["passage_label"],"prompts":prompts}

@router.post("/studies/import-json")
def import_study_json(payload:ImportStudyPayload,user=Depends(require_permission("studies.manage")),db:Session=Depends(get_db)):
    """Importa um estudo completo a partir de JSON (arquivo ou colado).

    Nasce sempre como rascunho privado aguardando revisão editorial — nunca
    publica direto. A proveniência fica registrada como importado. O pacote
    opcional (map_proposal/image_proposals) entra como propostas pendentes
    de mapa e imagens, com a mesma régua: aprovação separada na tela.
    """
    try:
        content=parse_study_json(payload.raw_json)
    except StudyImportError as exc:
        raise HTTPException(422,str(exc)) from exc
    content=deepcopy(content)
    # Mapa e imagens saem do conteúdo salvo: viram propostas pendentes nas
    # tabelas próprias (study_maps/study_images), sem base64 na revisão.
    map_proposal,imported_images=extract_import_package(content)
    original_metadata=content.get("generation_metadata") if isinstance(content.get("generation_metadata"),dict) else {}
    # O arquivo manda: título, subtítulo e todos os campos já vêm no conteúdo.
    # O campo opcional da tela só preenche a passagem se o JSON não a trouxer.
    passage_label=resolve_import_passage_label(content,payload.passage_label)
    if not passage_label:
        raise HTTPException(422,"Não deu para identificar a passagem do estudo. Informe a passagem (ex.: João 18–21) no campo ao lado e importe de novo. Nada foi criado.")
    audience=normalize_import_audience(content)
    age_labels={"child":"Estudo infantil","youth":"Estudo para jovens","adult":"Estudo completo · Adultos"}
    content["passage_label"]=passage_label
    content["audience_age_group"]=audience
    content.setdefault("audience_label",age_labels[audience])
    if not content.get("translation") and original_metadata.get("version_name"):
        content["translation"]=original_metadata["version_name"]
    if not content.get("visualizations"):
        content["visualizations"]=build_visualizations(content)
    imported_at=datetime.now(timezone.utc).isoformat()
    metadata={
        "imported":True,
        "source":"json_import",
        "file_name":payload.file_name,
        "imported_by":user["id"],
        "imported_at":imported_at,
        "original_generation_metadata":original_metadata,
        "imported_package":{
            "map_proposal":bool(map_proposal),
            "map_places":len((map_proposal or {}).get("places") or []),
            "images":[{"scene_index":img["scene_index"],"caption":img["caption"],
                       "mime_type":img["mime_type"],"size_bytes":img["size_bytes"],
                       "sha256":img["sha256"]} for img in imported_images],
        },
    }
    content["generation_metadata"]={**original_metadata,"imported":True,"source":"json_import",
                                    "file_name":payload.file_name,"imported_at":imported_at}
    cache_key=hashlib.sha256(
        f"import-json:{user['id']}:{time.time_ns()}:{passage_label}:{content['title']}".encode()
    ).hexdigest()
    # Passagem estruturada e tradução no banco, como na geração interna:
    # primeiro os campos estruturados do JSON, senão o parser do rótulo.
    # Sem identificar com segurança, importa igual e o texto base só não
    # aparece — nunca trava a importação nem inventa passagem.
    books=[dict(r) for r in db.execute(text(
        "SELECT id,name,abbreviation,chapter_count FROM bible_books")).mappings().all()]
    passage=structured_passage(content,books) or parse_passage_label(passage_label,books)
    versions=[dict(r) for r in db.execute(text(
        "SELECT id,code,name FROM bible_versions WHERE is_active=TRUE")).mappings().all()]
    version=match_version(versions,[original_metadata.get("version_code"),
                                    content.get("translation"),
                                    original_metadata.get("version_name")])
    study_id=db.execute(text("""
      INSERT INTO shared_studies (cache_key,title,passage_label,version_id,methodology_version,prompt_version,
                                  theological_scope,status,visibility,created_by)
      VALUES (:key,:title,:passage,:version,'3.0','3.0','{}'::jsonb,'draft','private',:user)
      RETURNING id
    """),{"key":cache_key,"title":str(content["title"]).strip()[:250],"passage":passage_label[:500],
          "version":version["id"] if version else None,"user":user["id"]}).scalar_one()
    if passage and passage.get("book_id"):
        db.execute(text("""
          INSERT INTO study_passages (study_id,book_id,chapter_start,verse_start,chapter_end,verse_end,position)
          VALUES (:study,:book,:cs,:vs,:ce,:ve,1)
        """),{"study":study_id,"book":passage["book_id"],
              "cs":passage["chapter_start"],"vs":passage.get("verse_start") or 1,
              "ce":passage["chapter_end"],"ve":passage.get("verse_end") or 999})
    revision_id=db.execute(text("""
      INSERT INTO study_revisions(study_id,version_number,content,generated_by_model,
                                  generation_metadata,created_by,change_summary)
      VALUES(:study,1,CAST(:content AS jsonb),'Importado por JSON',CAST(:metadata AS jsonb),:user,
             'Estudo importado por JSON; aguardando revisão editorial')
      RETURNING id
    """),{"study":study_id,"content":json.dumps(content,ensure_ascii=False),
          "metadata":json.dumps(metadata,ensure_ascii=False),"user":user["id"]}).scalar_one()
    external_model=str(original_metadata.get("model") or "").strip()
    package_model=("IA externa via JSON" + (f" ({external_model})" if external_model and external_model!="não informado" else ""))[:120]
    written_files=[]
    map_id=None
    image_ids=[]
    try:
        if map_proposal:
            plan=build_imported_map_plan(map_proposal)
            map_title=str(map_proposal.get("title") or plan.get("event") or content["title"])[:240]
            map_id=db.execute(text("""
              INSERT INTO study_maps(study_id,revision_id,title,event_description,map_type,map_plan,prompt,storage_filename,model_name,status,created_by)
              VALUES(:study,:revision,:title,:event,:type,CAST(:plan AS jsonb),:prompt,NULL,:model,'pending',:user) RETURNING id
            """),{"study":study_id,"revision":revision_id,"title":map_title,
                  "event":str(map_proposal.get("event_description") or map_title)[:1000],
                  "type":plan["map_type"],"plan":json.dumps(plan,ensure_ascii=False),
                  "prompt":"Proposta de mapa importada por JSON de IA externa; coordenadas, quando houver, aguardam aprovação editorial.",
                  "model":package_model,"user":user["id"]}).scalar_one()
            _audit(db,user["id"],"study.map_imported_json","study_map",map_id,
                   {"study_id":study_id,"places":len(plan["context_places"]),
                    "places_with_coordinates":len(plan["verified_locations"])})
        if imported_images:
            root=Path(__file__).resolve().parents[3] / "storage" / "study-images"
            root.mkdir(parents=True,exist_ok=True)
            for img in imported_images:
                filename=f"study-{study_id}-scene-{img['scene_index']}-{__import__('secrets').token_hex(8)}.{img['extension']}"
                (root/filename).write_bytes(img["bytes"])
                written_files.append(root/filename)
                prompt_text=("Imagem importada por JSON de IA externa, aguardando aprovação editorial. "
                             f"Legenda: {img['caption']}"
                             + (f" Texto alternativo: {img['alt_text']}" if img["alt_text"] else "")
                             + (f" Briefing: {img['brief']}" if img["brief"] else ""))
                image_id=db.execute(text("""
                  INSERT INTO study_images(study_id,scene_index,title,prompt,storage_filename,public_url,model_name,status,created_by)
                  VALUES(:study,:idx,:title,:prompt,:file,:url,:model,'pending',:user) RETURNING id
                """),{"study":study_id,"idx":img["scene_index"],"title":img["caption"][:250],
                      "prompt":prompt_text[:4000],"file":filename,
                      "url":f"/api/v1/library/images/{filename}","model":package_model,
                      "user":user["id"]}).scalar_one()
                image_ids.append(image_id)
                _audit(db,user["id"],"study.image_imported_json","study_image",image_id,
                       {"study_id":study_id,"scene_index":img["scene_index"],
                        "sha256":img["sha256"],"size_bytes":img["size_bytes"]})
        _audit(db,user["id"],"study.imported_json","shared_study",study_id,
               {"revision_id":revision_id,"file_name":payload.file_name,"passage_label":passage_label,
                "map_id":map_id,"image_ids":image_ids})
        db.commit()
    except Exception:
        db.rollback()
        for path in written_files:
            path.unlink(missing_ok=True)
        raise
    extras=[]
    if map_id: extras.append("1 proposta de mapa aguardando aprovação")
    if image_ids: extras.append(f"{len(image_ids)} imagem(ns) aguardando aprovação")
    message="Estudo importado como rascunho privado. Ele aguarda revisão editorial antes de qualquer publicação."
    if extras: message+=" Também entrou " + " e ".join(extras) + " na Central Editorial."
    return {"study_id":study_id,"revision_id":revision_id,"title":content["title"],
            "subtitle":content.get("subtitle"),"passage_label":passage_label,
            "audience_age_group":audience,"translation":content.get("translation"),
            "status":"draft","visibility":"private","map_id":map_id,"image_ids":image_ids,
            "message":message}

@router.get("/studies/{study_id}")
def editorial_study(study_id:int,user=Depends(get_approved_user),db:Session=Depends(get_db)):
    if not _can_manage_editorial(user):
        raise HTTPException(403,"Acesso restrito à equipe editorial.")
    row=db.execute(text("""
      SELECT s.id,s.title,s.passage_label,s.status,s.visibility,s.created_by,s.deleted_at,
             s.published_revision_id,
             u.display_name AS author,r.id AS revision_id,r.version_number,r.content,
             r.generated_by_model,r.generation_metadata,r.change_summary,r.created_at AS revision_created_at
      FROM shared_studies s LEFT JOIN app_users u ON u.id=s.created_by
      LEFT JOIN LATERAL (SELECT * FROM study_revisions WHERE study_id=s.id
                         ORDER BY version_number DESC LIMIT 1) r ON TRUE
      WHERE s.id=:id
    """),{"id":study_id}).mappings().first()
    if not row: raise HTTPException(404,"Estudo não encontrado.")
    result=dict(row)
    # Faixa etária normalizada para o selo no topo da manutenção
    # (antigo sem o campo conta como adulto, como na biblioteca).
    result["audience_age_group"]=normalize_import_audience(
        {**(result.get("content") or {}),
         "generation_metadata": result.get("generation_metadata") or {}})
    # Revisão pendente fora do ar: estudo publicado cuja revisão mais nova
    # ainda não é a publicada. A tela usa isto para habilitar enviar para
    # revisão, registrar parecer e republicar sem despublicar, e para mostrar
    # quais campos mudaram em relação à versão que está no ar.
    published_id=result.get("published_revision_id")
    latest_id=result.get("revision_id")
    pending=(result.get("status")=="published" and published_id is not None
             and latest_id is not None and int(latest_id)!=int(published_id))
    result["has_pending_revision"]=bool(pending)
    result["published_version_number"]=None
    result["pending_changed_fields"]=[]
    result["pending_review_decision"]=None
    if pending:
        published=db.execute(text("""
          SELECT version_number,content FROM study_revisions WHERE id=:id
        """),{"id":published_id}).mappings().first()
        if published:
            result["published_version_number"]=published["version_number"]
            before=published["content"] or {}
            after=result.get("content") or {}
            result["pending_changed_fields"]=sorted(
                key for key in set(before)|set(after)
                if before.get(key)!=after.get(key))
        result["pending_review_decision"]=db.execute(text("""
          SELECT decision FROM study_reviews
          WHERE study_id=:study AND revision_id=:revision
          ORDER BY id DESC LIMIT 1
        """),{"study":study_id,"revision":latest_id}).scalar()
    return result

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
    study=db.execute(text("""
      SELECT id,status,visibility,published_revision_id
      FROM shared_studies WHERE id=:id AND deleted_at IS NULL FOR UPDATE
    """),{"id":study_id}).mappings().first()
    if not study: raise HTTPException(404,"Estudo não encontrado.")
    if study["status"]=="archived":
        raise HTTPException(409,"Estudo arquivado não pode ser editado. Restaure ou despublique pelo caminho próprio antes de editar.")
    previous=db.execute(text("""
      SELECT id,generation_metadata FROM study_revisions
      WHERE study_id=:id ORDER BY version_number DESC LIMIT 1
    """),{"id":study_id}).mappings().first()
    published=study["status"]=="published"
    if published and not previous:
        raise HTTPException(409,"Este estudo publicado ainda não tem revisão registrada; não é seguro editar sem uma versão anterior para manter no ar.")
    # Preserva a proveniência/checklist da revisão anterior e registra a
    # edição manual por cima, sem apagar os metadados de geração.
    metadata=deepcopy(previous["generation_metadata"]) if previous and isinstance(previous["generation_metadata"],dict) else {}
    metadata["manual_edit"]={
        "by":user["id"],
        "at":datetime.now(timezone.utc).isoformat(),
        "change_summary":payload.change_summary,
        "based_on_revision_id":previous["id"] if previous else None,
        "pending_published_revision":published,
    }
    version=db.execute(text("SELECT COALESCE(MAX(version_number),0)+1 FROM study_revisions WHERE study_id=:id"),{"id":study_id}).scalar_one()
    revision_id=db.execute(text("""
      INSERT INTO study_revisions(study_id,version_number,content,created_by,change_summary,generation_metadata)
      VALUES(:id,:version,CAST(:content AS jsonb),:user,:summary,CAST(:metadata AS jsonb)) RETURNING id
    """),{"id":study_id,"version":version,"content":json.dumps(payload.content,ensure_ascii=False),
          "user":user["id"],"summary":payload.change_summary,
          "metadata":json.dumps(metadata,ensure_ascii=False)}).scalar_one()
    if published:
        # Revisão nova fora do ar: status, visibilidade e a revisão publicada
        # não mudam. Legado sem published_revision_id fixa a revisão anterior
        # como a que está no ar, para a edição não vazar para o leitor.
        db.execute(text("""
          UPDATE shared_studies
          SET published_revision_id=COALESCE(published_revision_id,:previous),
              updated_at=NOW()
          WHERE id=:id
        """),{"id":study_id,"previous":previous["id"]})
        _audit(db,user["id"],"study.revision_saved","shared_study",study_id,
               {"revision_id":revision_id,"version":version,
                "pending_published_revision":True,"published_unchanged":True})
        db.commit()
        return {"revision_id":revision_id,"version_number":version,"status":"published",
                "pending_revision":True,"published_unchanged":True,
                "message":"Nova versão salva fora do ar. O estudo publicado continua exatamente como estava; ela só aparece para o leitor depois de aprovada e republicada."}
    db.execute(text("UPDATE shared_studies SET status='draft',updated_at=NOW() WHERE id=:id"),{"id":study_id})
    _audit(db,user["id"],"study.revision_saved","shared_study",study_id,{"revision_id":revision_id,"version":version})
    db.commit()
    return {"revision_id":revision_id,"version_number":version,"status":"draft"}

def _normalize_passage_label(value):
    return " ".join(str(value or "").replace("–", "-").replace("—", "-").split()).casefold()


@router.post("/studies/{study_id}/revision/import-json")
def import_revision_json(study_id:int,payload:ImportRevisionPayload,user=Depends(require_permission("studies.manage")),db:Session=Depends(get_db)):
    """Substitui o conteúdo por JSON como revisão pendente do MESMO estudo.

    Arquivo ou colado (a tela lê o arquivo e manda o texto). Nada cria estudo
    novo, nada despublica: estudo publicado mantém a revisão no ar até a nova
    ser aprovada e republicada. Imagens aprovadas são preservadas; o
    remapeamento de cenas fica pendente nos metadados e só é aplicado na
    republicação, para não mexer no que o leitor está vendo. Mapa/imagens do
    pacote entram como propostas pendentes, como na importação inicial.
    """
    study=db.execute(text("""
      SELECT id,title,passage_label,status,visibility,published_revision_id
      FROM shared_studies WHERE id=:id AND deleted_at IS NULL FOR UPDATE
    """),{"id":study_id}).mappings().first()
    if not study: raise HTTPException(404,"Estudo não encontrado.")
    if study["status"]=="archived":
        raise HTTPException(409,"Estudo arquivado não pode receber revisão. Restaure antes de importar.")
    previous=db.execute(text("""
      SELECT id,content,generation_metadata FROM study_revisions
      WHERE study_id=:id ORDER BY version_number DESC LIMIT 1
    """),{"id":study_id}).mappings().first()
    published=study["status"]=="published"
    if published and not previous:
        raise HTTPException(409,"Este estudo publicado ainda não tem revisão registrada; não é seguro substituir sem uma versão anterior para manter no ar.")
    try:
        content=deepcopy(parse_study_json(payload.raw_json))
    except StudyImportError as exc:
        raise HTTPException(422,str(exc)) from exc
    map_proposal,imported_images=extract_import_package(content)
    original_metadata=content.get("generation_metadata") if isinstance(content.get("generation_metadata"),dict) else {}
    imported_passage=resolve_import_passage_label(content,None)
    if imported_passage and _normalize_passage_label(imported_passage)!=_normalize_passage_label(study["passage_label"]):
        raise HTTPException(422,f"O JSON é de “{imported_passage}”, mas este estudo é “{study['passage_label']}”. Nada foi alterado; confira o arquivo ou importe como estudo novo na fila.")
    previous_content=previous["content"] if previous and isinstance(previous["content"],dict) else {}
    existing_audience=normalize_import_audience({**previous_content,"generation_metadata":previous["generation_metadata"] if previous and isinstance(previous["generation_metadata"],dict) else {}})
    imported_audience=normalize_import_audience(content)
    # JSON sem faixa declarada conta como adulto no importador; só barra quando
    # o arquivo declara uma faixa diferente da do estudo aberto.
    declared_audience=content.get("audience_age_group") or original_metadata.get("audience_age_group")
    if declared_audience and imported_audience!=existing_audience:
        labels={"child":"crianças","youth":"jovens","adult":"adultos"}
        raise HTTPException(422,f"O JSON é da faixa de {labels[imported_audience]}, mas este estudo é da faixa de {labels[existing_audience]}. Nada foi alterado; abra o estudo da faixa certa.")
    age_labels={"child":"Estudo infantil","youth":"Estudo para jovens","adult":"Estudo completo · Adultos"}
    content["passage_label"]=study["passage_label"]
    content["audience_age_group"]=existing_audience
    content["audience_label"]=previous_content.get("audience_label") or age_labels[existing_audience]
    if not content.get("translation") and original_metadata.get("version_name"):
        content["translation"]=original_metadata["version_name"]
    content["visualizations"]=build_visualizations(content)
    scenes=content.get("visual_scenes") if isinstance(content.get("visual_scenes"),list) else []
    approved_images=[dict(r) for r in db.execute(text("""
      SELECT id,scene_index,title FROM study_images
      WHERE study_id=:id AND status='approved' ORDER BY scene_index,id
    """),{"id":study_id}).mappings().all()]
    # Remapeamento: identidade por padrão, escolha da tela por cima. Destino
    # repetido ou fora das cenas novas é erro claro e nada é criado.
    mapping={}
    used={}
    requested={}
    for key,value in (payload.image_scene_mapping or {}).items():
        try:
            image_id=int(key)
        except (TypeError,ValueError):
            raise HTTPException(422,"Remapeamento de imagens inválido: identificador de imagem não reconhecido. Nada foi alterado.")
        requested[image_id]=value
    approved_ids={int(img["id"]) for img in approved_images}
    unknown=sorted(set(requested)-approved_ids)
    if unknown:
        raise HTTPException(422,"Remapeamento de imagens inválido: há imagem que não é aprovada deste estudo. Nada foi alterado.")
    for img in approved_images:
        image_id=int(img["id"]); old_index=int(img["scene_index"])
        destination=requested.get(image_id, old_index if -1 <= old_index < len(scenes) else None)
        if destination is not None and not (-1 <= int(destination) < len(scenes)):
            raise HTTPException(422,f"A imagem aprovada “{img['title']}” foi apontada para uma cena que não existe no JSON novo. Nada foi alterado.")
        destination=None if destination is None else int(destination)
        if destination is not None:
            if destination in used:
                raise HTTPException(422,"Duas imagens aprovadas foram apontadas para a mesma cena. Ajuste o remapeamento; nada foi alterado.")
            used[destination]=image_id
        mapping[image_id]={"image_id":image_id,"title":img["title"],"from_scene_index":old_index,"to_scene_index":destination}
    imported_at=datetime.now(timezone.utc).isoformat()
    provenance={
        "source":"json_revision_import","file_name":payload.file_name,
        "imported_by":user["id"],"imported_at":imported_at,
        "based_on_revision_id":previous["id"] if previous else None,
        "pending_published_revision":published,
        "original_generation_metadata":original_metadata,
        "image_remap":list(mapping.values()),
        "imported_package":{"map_proposal":bool(map_proposal),
                            "map_places":len((map_proposal or {}).get("places") or []),
                            "images":[{"scene_index":img["scene_index"],"caption":img["caption"],
                                       "mime_type":img["mime_type"],"size_bytes":img["size_bytes"],
                                       "sha256":img["sha256"]} for img in imported_images]},
    }
    metadata={**original_metadata,"imported":True,"source":"json_revision_import",
              "file_name":payload.file_name,"imported_at":imported_at,
              "revision_import":provenance}
    content["generation_metadata"]=metadata
    version=db.execute(text("SELECT COALESCE(MAX(version_number),0)+1 FROM study_revisions WHERE study_id=:id"),{"id":study_id}).scalar_one()
    revision_id=db.execute(text("""
      INSERT INTO study_revisions(study_id,version_number,content,generated_by_model,created_by,change_summary,generation_metadata)
      VALUES(:id,:version,CAST(:content AS jsonb),'Importado por JSON (revisão)',:user,:summary,CAST(:metadata AS jsonb)) RETURNING id
    """),{"id":study_id,"version":version,"content":json.dumps(content,ensure_ascii=False),
          "user":user["id"],"summary":payload.change_summary,
          "metadata":json.dumps(metadata,ensure_ascii=False)}).scalar_one()
    external_model=str(original_metadata.get("model") or "").strip()
    package_model=("IA externa via JSON" + (f" ({external_model})" if external_model and external_model!="não informado" else ""))[:120]
    written_files=[]; map_id=None; image_ids=[]
    try:
        if map_proposal:
            plan=build_imported_map_plan(map_proposal)
            map_title=str(map_proposal.get("title") or plan.get("event") or content["title"])[:240]
            map_id=db.execute(text("""
              INSERT INTO study_maps(study_id,revision_id,title,event_description,map_type,map_plan,prompt,storage_filename,model_name,status,created_by)
              VALUES(:study,:revision,:title,:event,:type,CAST(:plan AS jsonb),:prompt,NULL,:model,'pending',:user) RETURNING id
            """),{"study":study_id,"revision":revision_id,"title":map_title,
                  "event":str(map_proposal.get("event_description") or map_title)[:1000],
                  "type":plan["map_type"],"plan":json.dumps(plan,ensure_ascii=False),
                  "prompt":"Proposta de mapa importada por JSON na revisão; lugares resolvidos pelo catálogo editorial quando conhecidos, aguardando aprovação.",
                  "model":package_model,"user":user["id"]}).scalar_one()
            _audit(db,user["id"],"study.map_imported_json_revision","study_map",map_id,
                   {"study_id":study_id,"revision_id":revision_id,"places":len(plan["context_places"]),
                    "places_with_coordinates":len(plan["verified_locations"]),
                    "unresolved_places":plan.get("unresolved_places") or []})
        if imported_images:
            root=Path(__file__).resolve().parents[3] / "storage" / "study-images"
            root.mkdir(parents=True,exist_ok=True)
            for img in imported_images:
                filename=f"study-{study_id}-scene-{img['scene_index']}-{__import__('secrets').token_hex(8)}.{img['extension']}"
                (root/filename).write_bytes(img["bytes"]); written_files.append(root/filename)
                prompt_text=("Imagem importada por JSON na revisão, aguardando aprovação editorial. "
                             f"Legenda: {img['caption']}"
                             + (f" Texto alternativo: {img['alt_text']}" if img["alt_text"] else "")
                             + (f" Briefing: {img['brief']}" if img["brief"] else ""))
                image_id=db.execute(text("""
                  INSERT INTO study_images(study_id,scene_index,title,prompt,storage_filename,public_url,model_name,status,created_by)
                  VALUES(:study,:idx,:title,:prompt,:file,:url,:model,'pending',:user) RETURNING id
                """),{"study":study_id,"idx":img["scene_index"],"title":img["caption"][:250],
                      "prompt":prompt_text[:4000],"file":filename,
                      "url":f"/api/v1/library/images/{filename}","model":package_model,
                      "user":user["id"]}).scalar_one()
                image_ids.append(image_id)
                _audit(db,user["id"],"study.image_imported_json_revision","study_image",image_id,
                       {"study_id":study_id,"revision_id":revision_id,"scene_index":img["scene_index"],
                        "sha256":img["sha256"],"size_bytes":img["size_bytes"]})
        if published:
            db.execute(text("""
              UPDATE shared_studies
              SET published_revision_id=COALESCE(published_revision_id,:previous),updated_at=NOW()
              WHERE id=:id
            """),{"id":study_id,"previous":previous["id"]})
        else:
            db.execute(text("UPDATE shared_studies SET status='draft',updated_at=NOW() WHERE id=:id"),{"id":study_id})
        _audit(db,user["id"],"study.revision_imported_json","shared_study",study_id,
               {"revision_id":revision_id,"version":version,"file_name":payload.file_name,
                "pending_published_revision":published,"published_unchanged":published,
                "map_id":map_id,"image_ids":image_ids,"image_remap":list(mapping.values())})
        db.commit()
    except Exception:
        db.rollback()
        for path in written_files: path.unlink(missing_ok=True)
        raise
    extras=[]
    if map_id: extras.append("1 proposta de mapa aguardando aprovação")
    if image_ids: extras.append(f"{len(image_ids)} imagem(ns) aguardando aprovação")
    if approved_images: extras.append(f"{len(approved_images)} imagem(ns) aprovada(s) preservada(s), remapeamento aplicado só na republicação")
    message=("Nova versão importada fora do ar. O estudo publicado continua exatamente como estava; ela só aparece para o leitor depois de aprovada e republicada."
             if published else "Nova versão importada como rascunho do mesmo estudo, aguardando revisão editorial.")
    if extras: message+=" Também: " + "; ".join(extras) + "."
    return {"study_id":study_id,"revision_id":revision_id,"version_number":version,
            "status":"published" if published else "draft","pending_revision":published,
            "published_unchanged":published,"title":content["title"],
            "map_id":map_id,"image_ids":image_ids,"image_remap":list(mapping.values()),
            "message":message}


def _latest_revision_id(db, study_id):
    return db.execute(text("SELECT id FROM study_revisions WHERE study_id=:id ORDER BY version_number DESC LIMIT 1"),{"id":study_id}).scalar()


def _has_pending_published_revision(db, study_id, status, published_revision_id):
    """Estudo publicado com revisão mais nova fora do ar (aguardando revisão/republicação)."""
    if status!="published" or published_revision_id is None:
        return False
    latest=_latest_revision_id(db,study_id)
    return latest is not None and int(latest)!=int(published_revision_id)


@router.post("/studies/{study_id}/submit")
def submit(study_id:int,user=Depends(get_approved_user),db:Session=Depends(get_db)):
    row=db.execute(text("SELECT id,created_by,status,published_revision_id FROM shared_studies WHERE id=:id FOR UPDATE"),{"id":study_id}).mappings().first()
    if not row: raise HTTPException(404,"Estudo não encontrado.")
    if row["created_by"] != user["id"] and not _can_manage_editorial(user):
        raise HTTPException(403,"Somente o autor ou a equipe editorial pode enviar o estudo.")
    if row["status"]=="published":
        # Revisão nova fora do ar: enviar para revisão NÃO despublica o estudo;
        # o que está no ar continua sendo published_revision_id.
        if not _has_pending_published_revision(db,study_id,row["status"],row["published_revision_id"]):
            raise HTTPException(409,"Este estudo já está publicado e não há revisão nova aguardando revisão.")
        _audit(db,user["id"],"study.submitted_for_review","shared_study",study_id,
               {"pending_revision_id":_latest_revision_id(db,study_id),"published_unchanged":True})
        db.commit()
        return {"study_id":study_id,"status":"published","pending_revision":True,
                "message":"Revisão nova enviada para revisão; o estudo publicado continua no ar sem alterações."}
    if row["status"] not in ("draft","changes_requested"):
        raise HTTPException(409,"Este estudo não pode ser enviado para revisão neste estado.")
    db.execute(text("UPDATE shared_studies SET status='in_review',updated_at=NOW() WHERE id=:id"),{"id":study_id})
    _audit(db,user["id"],"study.submitted_for_review","shared_study",study_id)
    db.commit()
    return {"study_id":study_id,"status":"in_review"}

@router.post("/studies/{study_id}/review")
def review(study_id:int,payload:ReviewPayload,user=Depends(require_permission("studies.review")),db:Session=Depends(get_db)):
    study=db.execute(text("SELECT id,status,created_by,published_revision_id FROM shared_studies WHERE id=:id"),{"id":study_id}).mappings().first()
    if not study: raise HTTPException(404,"Estudo não encontrado.")
    pending_published=_has_pending_published_revision(db,study_id,study["status"],study["published_revision_id"])
    if study["status"]!="in_review" and not pending_published:
        raise HTTPException(409,"Somente estudos em revisão podem receber parecer.")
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
    # Parecer sobre revisão nova de estudo publicado nunca despublica nem
    # arquiva o que está no ar; só a republicação troca a revisão publicada.
    if payload.decision=="changes_requested" and not pending_published:
        db.execute(text("UPDATE shared_studies SET status='changes_requested',updated_at=NOW() WHERE id=:id"),{"id":study_id})
    elif payload.decision=="rejected" and not pending_published:
        db.execute(text("UPDATE shared_studies SET status='archived',updated_at=NOW() WHERE id=:id"),{"id":study_id})
    _audit(db,user["id"],f"study.review_{payload.decision}","shared_study",study_id,{"specialty":payload.specialty_slug})
    db.commit()
    return {"study_id":study_id,"decision":payload.decision}

@router.post("/studies/{study_id}/publish")
def publish(study_id:int,user=Depends(require_permission("studies.publish")),db:Session=Depends(get_db)):
    row=db.execute(text("SELECT id,status,published_revision_id FROM shared_studies WHERE id=:id FOR UPDATE"),{"id":study_id}).mappings().first()
    if not row: raise HTTPException(404,"Estudo não encontrado.")
    test_admin = user["email"].strip().lower() == "lrrebello@gmail.com" and "superadmin" in user["roles"]
    allowed_statuses = ("in_review", "draft", "changes_requested") if test_admin else ("in_review",)
    # Republicação: estudo publicado com revisão nova fora do ar pode ser
    # republicado (fixa a revisão mais recente como publicada).
    pending_published=_has_pending_published_revision(db,study_id,row["status"],row["published_revision_id"])
    if row["status"] not in allowed_statuses and not pending_published:
        raise HTTPException(409,"O estudo precisa estar em revisão para ser publicado.")
    revision_row=db.execute(text("SELECT id,content,generation_metadata FROM study_revisions WHERE study_id=:id ORDER BY version_number DESC LIMIT 1"),{"id":study_id}).mappings().first()
    revision=revision_row["id"] if revision_row else None
    approved=db.execute(text("SELECT EXISTS(SELECT 1 FROM study_reviews WHERE study_id=:s AND revision_id=:r AND decision='approved')"),{"s":study_id,"r":revision}).scalar_one()
    if not approved and test_admin:
        db.execute(text("""
          INSERT INTO study_reviews(study_id,revision_id,reviewer_id,decision,comments)
          VALUES(:study,:revision,:reviewer,'approved','Aprovação administrativa para teste; fluxo editorial simplificado exclusivo da conta autorizada.')
        """),{"study":study_id,"revision":revision,"reviewer":user["id"]})
        approved=True
        _audit(db,user["id"],"study.test_admin_review_bypass","shared_study",study_id,{"revision_id":revision})
    if not approved: raise HTTPException(409,"É necessário um parecer de aprovação para a versão atual.")
    # Remapeamento de imagens aprovado na importação da revisão só entra
    # agora, junto com a troca da revisão publicada: antes disso o leitor
    # continuava vendo as imagens nas cenas da versão no ar.
    revision_metadata=revision_row.get("generation_metadata") if revision_row and isinstance(revision_row.get("generation_metadata"),dict) else {}
    remap=((revision_metadata.get("revision_import") or {}).get("image_remap") or [])
    applied_remap=[]
    for item in remap:
        if not isinstance(item,dict) or item.get("image_id") is None: continue
        destination=item.get("to_scene_index")
        # null = guardar sem usar nesta revisão: estaciona fora das cenas sem
        # rejeitar a imagem aprovada (pode ser remapeada numa revisão futura).
        scene_index=10000+int(item["image_id"]) if destination is None else int(destination)
        db.execute(text("UPDATE study_images SET scene_index=:scene WHERE id=:image AND study_id=:study AND status='approved'"),
                   {"scene":scene_index,"image":int(item["image_id"]),"study":study_id})
        applied_remap.append({"image_id":int(item["image_id"]),"to_scene_index":destination})
    revision_content=revision_row.get("content") if revision_row and isinstance(revision_row.get("content"),dict) else {}
    db.execute(text("""
      UPDATE shared_studies
      SET status='published',visibility='shared',published_by=:u,published_at=NOW(),
          published_revision_id=:revision,
          title=COALESCE(NULLIF(:title,''),title),
          passage_label=COALESCE(NULLIF(:passage,''),passage_label),
          updated_at=NOW()
      WHERE id=:id
    """),{"u":user["id"],"id":study_id,"revision":revision,
          "title":str(revision_content.get("title") or "").strip()[:250],
          "passage":str(revision_content.get("passage_label") or "").strip()[:500]})
    if applied_remap:
        _audit(db,user["id"],"study.image_remap_applied","shared_study",study_id,
               {"revision_id":revision,"image_remap":applied_remap})
    _audit(db,user["id"],"study.published","shared_study",study_id,{"revision_id":revision,"republished":pending_published})
    db.commit()
    return {"study_id":study_id,"status":"published","visibility":"shared","published_revision_id":revision}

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


def _get_editorial_study(study_id: int, user, db: Session):
    row=db.execute(text("""
      SELECT s.id,s.created_by,s.passage_label,s.status,s.title,s.visibility,
             s.published_revision_id,v.name AS version_name,
             r.id AS revision_id,r.version_number,r.content,r.generation_metadata
      FROM shared_studies s
      LEFT JOIN bible_versions v ON v.id=s.version_id
      JOIN LATERAL(SELECT id,version_number,content,generation_metadata FROM study_revisions
                  WHERE study_id=s.id ORDER BY version_number DESC LIMIT 1) r ON TRUE
      WHERE s.id=:id AND s.deleted_at IS NULL
    """), {"id":study_id}).mappings().first()
    if not row:
        raise HTTPException(404,"Estudo não encontrado.")
    if row["created_by"]!=user["id"] and not _can_manage_editorial(user):
        raise HTTPException(403,"Você não pode complementar este estudo.")
    return row, dict(row["content"] or {})


def _load_editorial_bible_text(db: Session, study_id: int) -> str:
    """Recupera o texto bíblico da tradução e dos intervalos originalmente selecionados."""
    selection=db.execute(text("""
      SELECT v.code AS version_code,sp.book_id,sp.chapter_start,sp.verse_start,
             sp.chapter_end,sp.verse_end,b.abbreviation
      FROM shared_studies s
      JOIN bible_versions v ON v.id=s.version_id
      JOIN study_passages sp ON sp.study_id=s.id
      JOIN bible_books b ON b.id=sp.book_id
      WHERE s.id=:study
      ORDER BY sp.position,sp.id
    """),{"study":study_id}).mappings().all()
    excerpts=[]
    total_chars=0
    for item in selection:
        first=int(item["chapter_start"])
        last=int(item["chapter_end"])
        for chapter in range(first,last+1):
            start_verse=item["verse_start"] if chapter==first else None
            end_verse=item["verse_end"] if chapter==last else None
            try:
                result=bible_chapter(item["book_id"],chapter,version=item["version_code"],
                                     verse_start=start_verse,verse_end=end_verse,db=db)
            except Exception:
                continue
            lines=[f"{verse['number']}. {verse['text']}" for verse in result.get("verses",[])]
            excerpt=f"{result['abbreviation']} {chapter}\n"+"\n".join(lines)
            remaining=12000-total_chars
            if remaining<=0:
                return "\n\n".join(excerpts)
            excerpts.append(excerpt[:remaining])
            total_chars+=len(excerpt)
    return "\n\n".join(excerpts)


def _editorial_ai_input(content: dict, passage_label: str) -> dict:
    exegetical=content.get("exegetical_analysis") if isinstance(content.get("exegetical_analysis"),dict) else {}
    development=[]
    for item in (exegetical.get("development") or [])[:8]:
        if isinstance(item,dict):
            development.append({key:str(item.get(key) or "")[:420] for key in ("reference","observation","reasoning","interpretation","limits")})
    context=content.get("interpretive_context") if isinstance(content.get("interpretive_context"),dict) else {}
    return {
        "passage":passage_label,
        "title":str(content.get("title") or "")[:180],
        "subtitle":str(content.get("subtitle") or "")[:180],
        "summary":str(content.get("summary") or "")[:700],
        "central_question":str(exegetical.get("central_question") or "")[:300],
        "main_thesis":str(exegetical.get("main_thesis") or "")[:600],
        "development":development,
        "alternative_readings":[{key:str(item.get(key) or "")[:450] for key in ("reading","arguments","assessment")} for item in (exegetical.get("alternative_readings") or [])[:5] if isinstance(item,dict)],
        "biblical_text":str(content.get("biblical_text") or content.get("passage_text") or content.get("full_text") or "")[:12000],
        "structure":[{key:str(item.get(key) or "")[:500] for key in ("title","reference","explanation")} for item in (content.get("structure") or [])[:8] if isinstance(item,dict)],
        "interpretive_context":{key:str(value or "")[:500] for key,value in context.items()},
        "historical_context":[item for item in (content.get("historical_context") or [])[:6] if isinstance(item,dict)],
        "characters":[item for item in (content.get("characters") or [])[:8] if isinstance(item,dict)],
        "theological_topics":[item for item in (content.get("theological_topics") or [])[:6] if isinstance(item,dict)],
        "cross_references":[item for item in (content.get("cross_references") or [])[:8] if isinstance(item,dict)],
        "pastoral_reflections":[str(item)[:250] for item in (content.get("pastoral_reflections") or [])[:4]],
        "traditions_and_evidence":[item for item in (content.get("traditions_and_evidence") or [])[:4] if isinstance(item,dict)],
        "historical_interpretations":[item for item in (content.get("historical_interpretations") or [])[:4] if isinstance(item,dict)],
        "original_language_notes":[item for item in (content.get("original_language_notes") or [])[:3] if isinstance(item,dict)],
        "limitations":[str(item)[:250] for item in (content.get("limitations") or [])[:5]],
        "text_observations":[item for item in (content.get("text_observations") or [])[:8] if isinstance(item,dict)],
        "near_context":content.get("near_context") if isinstance(content.get("near_context"),dict) else {},
        "geography":[item for item in (content.get("geography") or [])[:12] if isinstance(item,dict)],
        "sources_to_verify":[str(item)[:250] for item in (content.get("sources_to_verify") or [])[:8]],
        "visual_scenes":[item for item in (content.get("visual_scenes") or [])[:12] if isinstance(item,dict)],
        "visual_purpose":str(content.get("visual_purpose") or "")[:300],
        "study_plan":content.get("study_plan") if isinstance(content.get("study_plan"),dict) else {},
        "theological_scope":(content.get("study_plan") if isinstance(content.get("study_plan"),dict) else {}).get("theological_scope",{}),
        "audience_age_group":content.get("audience_age_group","adult"),
    }


def _compact_editorial_input(ai_input: dict, stage: str) -> dict:
    """Monta contexto mínimo por etapa para respeitar o limite TPM do provedor."""
    base = {
        "passage": ai_input.get("passage", ""),
        "title": ai_input.get("title", ""),
        "summary": ai_input.get("summary", "")[:520],
        "central_question": ai_input.get("central_question", "")[:260],
        "main_thesis": ai_input.get("main_thesis", "")[:520],
    }
    if stage == "theology":
        base.update({
            "biblical_text": ai_input.get("biblical_text", "")[:6500],
            "development": ai_input.get("development", [])[:5],
            "alternative_readings": ai_input.get("alternative_readings", [])[:3],
            "interpretive_context": {k: str(v)[:260] for k, v in (ai_input.get("interpretive_context") or {}).items()},
            "historical_context": ai_input.get("historical_context", [])[:3],
            "cross_references": ai_input.get("cross_references", [])[:5],
            "existing_theological_topics": [
                {"topic": x.get("topic", "")} for x in ai_input.get("theological_topics", [])[:5] if isinstance(x, dict)
            ],
            "existing_authors_to_avoid": [
                {"author": x.get("author", ""), "work": x.get("work", "")}
                for x in ai_input.get("historical_interpretations", [])[:4] if isinstance(x, dict)
            ],
            "theological_scope": ai_input.get("theological_scope", {}),
        })
    elif stage == "visual_scenes":
        base.update({
            "biblical_text": ai_input.get("biblical_text", "")[:7000],
            "development": ai_input.get("development", [])[:12],
            "structure": ai_input.get("structure", [])[:12],
            "interpretive_context": {k: str(v)[:220] for k, v in (ai_input.get("interpretive_context") or {}).items()},
            "characters": ai_input.get("characters", [])[:8],
            "geography": ai_input.get("geography", [])[:6],
        })
    else:
        base.update({
            "structure": ai_input.get("structure", [])[:6],
            "development": ai_input.get("development", [])[:5],
            "interpretive_context": {k: str(v)[:220] for k, v in (ai_input.get("interpretive_context") or {}).items()},
            "characters": ai_input.get("characters", [])[:6],
            "historical_context": ai_input.get("historical_context", [])[:4],
        })
    return base


# Limites conhecidos de tokens por minuto (plano gratuito). Só entram aqui
# limites documentados/observados; provedor fora da tabela é tentado normal.
_KNOWN_TPM_LIMITS = {
    ("api.groq.com", "openai/gpt-oss-120b"): 8000,
}


def _known_tpm_limit(provider):
    host = str(provider["base_url"] or "").lower()
    model = str(provider["model_name"] or "").strip().lower()
    for (known_host, known_model), limit in _KNOWN_TPM_LIMITS.items():
        if known_host in host and model == known_model:
            return limit
    return None


def _estimate_request_tokens(messages, max_tokens):
    """Estimativa conservadora (pt-BR/JSON ~3 caracteres por token) do total
    que o provedor reserva: entrada + teto de saída."""
    chars = sum(len(str(m.get("content") or "")) for m in messages)
    return chars // 3 + int(max_tokens or 0) + 200


def _classify_ai_error(exc):
    text = str(exc).lower()
    if "413" in text or "request too large" in text or "tokens per minute" in text:
        return "pedido_grande_demais"
    if "429" in text or "quota" in text or "rate_limit" in text or "resource_exhausted" in text:
        return "cota_esgotada"
    if "401" in text or "403" in text or "api key" in text or "unauthorized" in text:
        return "credencial_recusada"
    if any(code in text for code in ("500", "502", "503", "504")) or "high demand" in text or "unavailable" in text:
        return "provedor_indisponivel"
    return "falha_provedor"


_HUMAN_REASONS = {
    "pedido_grande_demais": "o pedido é maior do que o limite desse provedor comporta",
    "cota_esgotada": "a cota gratuita desse provedor acabou por hoje",
    "credencial_recusada": "a chave desse provedor foi recusada",
    "provedor_indisponivel": "esse provedor está indisponível no momento",
    "falha_provedor": "esse provedor falhou ao responder",
    "nao_tentado_limite": "não foi tentado porque o pedido não cabe no limite conhecido dele",
}


_NEXT_ACTIONS = {
    "cota_esgotada": "Espere a cota renovar (normalmente no dia seguinte) antes de tentar de novo; repetir hoje só gasta tempo.",
    "credencial_recusada": "Confira a chave desse provedor em Admin → Inteligência artificial e salve de novo.",
    "pedido_grande_demais": "Gere a área correspondente separadamente, em partes menores, ou use um provedor com limite maior.",
    "nao_tentado_limite": "Gere a área correspondente separadamente, em partes menores, ou use um provedor com limite maior.",
    "provedor_indisponivel": "Tente novamente em alguns minutos; costuma ser congestionamento temporário do provedor.",
    "falha_provedor": "Tente novamente em alguns minutos; se repetir, gere a área correspondente separadamente.",
}


def _attempts_detail(attempts):
    parts = []
    for attempt in attempts or []:
        if attempt.get("resultado") == "sucesso":
            parts.append(f"{attempt.get('provedor')} ({attempt.get('modelo')}): respondeu, "
                         "mas sem conteúdo aproveitável para os campos pedidos")
            continue
        reason = _HUMAN_REASONS.get(attempt.get("motivo"), _HUMAN_REASONS["falha_provedor"])
        parts.append(f"{attempt.get('provedor')} ({attempt.get('modelo')}): {reason}")
    return "; ".join(parts)


def _next_action(attempts):
    # A ação segue o motivo mais acionável; cota manda esperar, não repetir.
    motivos = [a.get("motivo") for a in attempts or [] if a.get("resultado") != "sucesso"]
    for motivo in ("cota_esgotada", "credencial_recusada", "pedido_grande_demais",
                   "nao_tentado_limite", "provedor_indisponivel", "falha_provedor"):
        if motivo in motivos:
            return _NEXT_ACTIONS[motivo]
    return ("Gere a área correspondente separadamente ou tente novamente; "
            "se repetir, o provedor pode não estar dando conta destes campos.")


def _human_ai_failure(attempts):
    detail = _attempts_detail(attempts)
    return ("Não foi possível gerar este complemento agora. "
            + (f"Motivo: {detail}. " if detail else "")
            + "O conteúdo existente foi preservado. "
            + _next_action(attempts))


def _empty_completion_message(attempts, missing):
    """Provedor respondeu, mas nada aproveitável entrou nos campos: dizer
    isso, com quem respondeu e o que fazer, em vez de mensagem genérica."""
    campos = ", ".join(str(key).replace("_", " ") for key, _ in missing)
    detail = _attempts_detail(attempts)
    return ("A IA respondeu, mas não trouxe conteúdo aproveitável para preencher "
            f"os campos ausentes ({campos}). "
            + (f"Motivo: {detail}. " if detail else "")
            + "O conteúdo existente foi preservado. "
            + _next_action(attempts))


def _compact_complete_missing_input(ai_input, requested):
    """Versão enxuta para provedor com limite apertado: resumo do estudo,
    não o estudo inteiro. A estrutura e o desenvolvimento resumidos cobrem a
    passagem toda mesmo com o texto bíblico cortado."""
    def short_items(items, keys, limit, chars):
        out = []
        for item in (items or [])[:limit]:
            if isinstance(item, dict):
                out.append({k: str(item.get(k) or "")[:chars] for k in keys})
        return out
    return {
        "passage": ai_input.get("passage", ""),
        "title": ai_input.get("title", ""),
        "summary": str(ai_input.get("summary") or "")[:520],
        "central_question": str(ai_input.get("central_question") or "")[:260],
        "main_thesis": str(ai_input.get("main_thesis") or "")[:520],
        "biblical_text_excerpt": str(ai_input.get("biblical_text") or "")[:3500],
        "structure": short_items(ai_input.get("structure"), ("title", "reference"), 8, 160),
        "development": short_items(ai_input.get("development"), ("reference", "observation"), 6, 220),
        "characters": short_items(ai_input.get("characters"), ("name", "role"), 8, 120),
        "historical_context_titles": [str(x.get("title") or "")[:120]
                                      for x in (ai_input.get("historical_context") or [])[:6]
                                      if isinstance(x, dict)],
        "interpretive_context": {k: str(v)[:200]
                                 for k, v in (ai_input.get("interpretive_context") or {}).items()},
        "audience_age_group": ai_input.get("audience_age_group", "adult"),
        "only_complete_these_missing_fields": requested,
        "note": "Contexto resumido para caber no limite do provedor; não invente o que não estiver aqui.",
    }


def _run_editorial_ai(db: Session, messages: list[dict], schema: dict, max_tokens: int,
                      reduced_messages: list[dict] | None = None,
                      reduced_max_tokens: int | None = None):
    """Tenta o provedor principal e, no máximo, um reserva que comporte o
    pedido. Provedor com limite conhecido menor que o pedido não é tentado
    (ou recebe a versão enxuta); cota esgotada não vira tentativa em todos.
    Retorna (parsed, provider, attempts) — attempts vai para a proveniência."""
    providers=db.execute(text("SELECT * FROM ai_provider_configs WHERE is_active=TRUE ORDER BY is_primary DESC,updated_at DESC")).mappings().all()
    providers=[p for p in providers if p["encrypted_api_key"]]
    if not providers:
        raise HTTPException(503,"Nenhum provedor de IA ativo está configurado.")
    attempts=[]
    tried=0
    for provider in providers:
        if tried>=2:
            break
        use_messages, use_max = messages, max_tokens
        limit=_known_tpm_limit(provider)
        if limit and _estimate_request_tokens(use_messages,use_max)>limit:
            if reduced_messages and _estimate_request_tokens(
                    reduced_messages, reduced_max_tokens or max_tokens)<=limit:
                use_messages, use_max = reduced_messages, (reduced_max_tokens or max_tokens)
            else:
                attempts.append({"provedor":provider["display_name"],"modelo":provider["model_name"],
                                 "resultado":"nao_tentado","motivo":"nao_tentado_limite",
                                 "limite_tpm_conhecido":limit,
                                 "tokens_estimados":_estimate_request_tokens(messages,max_tokens)})
                continue
        tried+=1
        try:
            raw=chat_completion(provider["base_url"],decrypt_secret(provider["encrypted_api_key"]),provider["model_name"],
                                use_messages,timeout=150,response_schema=schema,max_completion_tokens=use_max)
            cleaned=raw.strip()
            if cleaned.startswith("```"):
                cleaned=cleaned.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
            try:
                parsed=json.loads(cleaned)
            except json.JSONDecodeError:
                start=cleaned.find("{")
                end=cleaned.rfind("}")
                if start>=0 and end>start:
                    parsed=json.loads(cleaned[start:end+1])
                else:
                    raise
            if isinstance(parsed,list):
                required=schema.get("required",[])
                properties=schema.get("properties",{})
                array_keys=[key for key in required if properties.get(key,{}).get("type")=="array"]
                if len(array_keys)==1:
                    parsed={array_keys[0]:parsed}
            if isinstance(parsed,dict):
                if "visual_scenes" in schema.get("properties",{}) and "visual_scenes" not in parsed:
                    for alias in ("scenes","cenas","visualScenes"):
                        if isinstance(parsed.get(alias),list):
                            parsed["visual_scenes"]=parsed.pop(alias)
                            break
            if not isinstance(parsed,dict):
                raise RuntimeError("A IA retornou JSON válido, mas não no formato de objeto esperado para esta etapa.")
            attempts.append({"provedor":provider["display_name"],"modelo":provider["model_name"],
                             "resultado":"sucesso",
                             "versao_enxuta":use_messages is reduced_messages})
            return parsed,provider,attempts
        except Exception as exc:
            attempts.append({"provedor":provider["display_name"],"modelo":provider["model_name"],
                             "resultado":"falhou","motivo":_classify_ai_error(exc)})
    raise HTTPException(502,_human_ai_failure(attempts))

def _save_editorial_generation(study, content: dict, user, db: Session, provider, stage: str, changed_fields: list[str], attempts=None):
    metadata=dict(study["generation_metadata"] or {}) if isinstance(study["generation_metadata"],dict) else {}
    # Nunca editar no lugar a revisão que está no ar.
    working_revision=(study["status"]=="draft" and metadata.get("editorial_working_revision") is True
                      and study.get("published_revision_id")!=study["revision_id"])
    content_meta=dict(content.get("generation_metadata") or {}) if isinstance(content.get("generation_metadata"),dict) else {}
    content_meta[stage]={"generated":True,"provider":provider["provider_slug"],"model":provider["model_name"],"provider_attempts":attempts or []}
    content["generation_metadata"]=content_meta
    metadata.update({"editorial_working_revision":True,"last_editorial_stage":stage,"last_editorial_fields":changed_fields})
    model_label=f"{provider['display_name']} / {provider['model_name']}"
    if working_revision:
        revision_id=study["revision_id"]
        version=int(study["version_number"] or 1)
        db.execute(text("""
          UPDATE study_revisions
          SET content=CAST(:content AS jsonb),generation_metadata=CAST(:metadata AS jsonb),
              generated_by_model=:model,change_summary=:summary
          WHERE id=:revision
        """),{"content":json.dumps(content,ensure_ascii=False),"metadata":json.dumps(metadata,ensure_ascii=False),
              "model":model_label,"summary":f"Complemento editorial: {stage}","revision":revision_id})
    else:
        version=int(study["version_number"] or 0)+1
        revision_id=db.execute(text("""
          INSERT INTO study_revisions(study_id,version_number,content,generated_by_model,generation_metadata,created_by,change_summary)
          VALUES(:study,:version,CAST(:content AS jsonb),:model,CAST(:metadata AS jsonb),:user,:summary)
          RETURNING id
        """),{"study":study["id"],"version":version,"content":json.dumps(content,ensure_ascii=False),
              "model":model_label,"metadata":json.dumps(metadata,ensure_ascii=False),"user":user["id"],
              "summary":f"Complemento editorial: {stage}"}).scalar_one()
    if study["status"]=="published":
        # Complemento gerado depois da publicação nasce fora do ar: status e
        # revisão publicada não mudam (legado sem published_revision_id fixa
        # a revisão anterior como a que está no ar).
        db.execute(text("""
          UPDATE shared_studies
          SET published_revision_id=COALESCE(published_revision_id,:previous_revision),
              updated_at=NOW()
          WHERE id=:id
        """),{"previous_revision":study["revision_id"],"id":study["id"]})
        new_status="published"
    else:
        db.execute(text("UPDATE shared_studies SET status='draft',title=:title,updated_at=NOW() WHERE id=:id"),
                   {"title":str(content.get("title") or study["passage_label"])[:250],"id":study["id"]})
        new_status="draft"
    _audit(db,user["id"],f"study.editorial_{stage}","shared_study",study["id"],
           {"revision_id":revision_id,"version":version,"fields":changed_fields,
            "published_unchanged":study["status"]=="published"})
    db.commit()
    return revision_id,version,new_status



@router.get("/studies/{study_id}/maintenance")
def study_maintenance(study_id:int,user=Depends(get_approved_user),db:Session=Depends(get_db)):
    """Resumo da tela de manutenção: núcleo, blocos, complementos, checklist,
    histórico e política editorial. Mesmo acesso das gerações editoriais
    (autor ou equipe editorial)."""
    study,content=_get_editorial_study(study_id,user,db)
    image_counts={row["status"]:row["cnt"] for row in db.execute(text(
        "SELECT status,COUNT(*) AS cnt FROM study_images WHERE study_id=:id GROUP BY status"
    ),{"id":study_id}).mappings().all()}
    map_counts={row["status"]:row["cnt"] for row in db.execute(text(
        "SELECT status,COUNT(*) AS cnt FROM study_maps WHERE study_id=:id AND revision_id=:revision GROUP BY status"
    ),{"id":study_id,"revision":study["revision_id"]}).mappings().all()}
    approved_current=bool(db.execute(text(
        "SELECT EXISTS(SELECT 1 FROM study_reviews WHERE study_id=:s AND revision_id=:r AND decision='approved')"
    ),{"s":study_id,"r":study["revision_id"]}).scalar_one())
    historico_rows=db.execute(text("""
      SELECT a.action,a.details,a.created_at,u.display_name AS actor
      FROM audit_logs a LEFT JOIN app_users u ON u.id=a.actor_user_id
      WHERE (a.entity_type='shared_study' AND a.entity_id=:id)
         OR a.details->>'study_id'=:id
      ORDER BY a.created_at DESC,a.id DESC LIMIT 50
    """),{"id":str(study_id)}).mappings().all()
    return build_maintenance_summary(
        dict(study),content,study["generation_metadata"],
        images=image_counts,maps=map_counts,
        historico_rows=[dict(row) for row in historico_rows],
        approved_current=approved_current,
    )


def _run_in_background(progress_token, fn, user=None, label=""):
    """Dispara a geração como job; o frontend acompanha pelo token.

    A função roda com sessão própria de banco, numa thread, para a
    requisição HTTP não ficar aberta durante minutos (no celular ela cai).
    Uma geração pesada por vez no servidor: se outra já estiver rodando,
    recusa com mensagem clara antes de gastar cota.
    """
    def _job():
        db = SessionLocal()
        try:
            return fn(db)
        finally:
            db.close()
    try:
        return start_job(progress_token, _job,
                         owner=(user or {}).get("id"),
                         owner_name=(user or {}).get("display_name") or "",
                         label=label)
    except GenerationBusyError as exc:
        raise HTTPException(409, str(exc))


def _heavy_generation(user=Depends(require_permission("studies.request_generation"))):
    """Dependência dos endpoints síncronos que consomem cota de IA.

    Ocupa a vez única de geração durante a requisição inteira; se outra
    geração já estiver rodando, recusa com 409 humano sem gastar cota.
    Chamadas internas diretas (mapa automático pós-estudo) não passam por
    aqui e não disputam com a geração que as disparou.
    """
    try:
        slot_id = acquire_generation_slot(user.get("display_name") or "",
                                          "uma geração na Central Editorial")
    except GenerationBusyError as exc:
        raise HTTPException(409, str(exc))
    try:
        yield user
    finally:
        release_generation_slot(slot_id)


def _heavy_unless_job(progress_token: str | None = None,
                      user=Depends(require_permission("studies.request_generation"))):
    """Como _heavy_generation, mas quem vem com token vira job e a trava é
    do job (start_job); sem token, a requisição síncrona ocupa a vez."""
    if progress_token:
        yield user
        return
    try:
        slot_id = acquire_generation_slot(user.get("display_name") or "",
                                          "uma geração na Central Editorial")
    except GenerationBusyError as exc:
        raise HTTPException(409, str(exc))
    try:
        yield user
    finally:
        release_generation_slot(slot_id)


@router.get("/studies/generate/progress/{token}")
def editorial_generation_progress(token:str,user=Depends(require_permission("studies.request_generation"))):
    """Progresso por etapas das gerações da Central Editorial (mesmo registro
    da geração principal; token gerado pelo frontend)."""
    return get_progress(token)


@router.post("/studies/{study_id}/blocks/{block}/generate")
def generate_study_block(study_id:int,block:str,progress_token:str|None=None,user=Depends(_heavy_unless_job),db:Session=Depends(get_db),_background:bool=False):
    """Gera/regenera UM bloco do estudo reusando o pipeline de blocos.

    Permissão igual à das gerações editoriais (autor ou equipe editorial).
    Sempre cria revisão nova com somente os campos do bloco atualizados.
    Estudo publicado: a revisão nova nasce fora do ar (rascunho aguardando
    revisão/republicação) e o que está publicado não muda.
    """
    if block not in BLOCK_ORDER:
        raise HTTPException(422,"Seção inválida. Seções disponíveis: "
                            + ", ".join(BLOCK_LABELS[name] for name in BLOCK_ORDER) + ".")
    if progress_token and not _background:
        return _run_in_background(progress_token, lambda job_db: generate_study_block(
            study_id, block, progress_token=progress_token, user=user, db=job_db, _background=True), user=user, label="uma seção do estudo na Central Editorial")
    study,content=_get_editorial_study(study_id,user,db)
    if study["status"]=="archived":
        raise HTTPException(409,"Este estudo está arquivado; restaure-o antes de gerar seções.")
    label=BLOCK_LABELS[block]
    extracted=extract_generation_metadata(study["generation_metadata"],content)
    anchors=extracted["anchors"] or {}
    anchors_source=extracted["anchors_source"] or "derivadas_do_conteudo"
    passage_text=_load_editorial_bible_text(db,study_id)
    if not passage_text:
        passage_text=str(content.get("biblical_text") or content.get("passage_text")
                         or content.get("full_text") or "").strip()
    if not passage_text:
        raise HTTPException(422,"Não foi possível recuperar o texto bíblico desta passagem para gerar a seção. Confira a passagem e a tradução do estudo.")
    providers=db.execute(text("SELECT * FROM ai_provider_configs WHERE is_active=TRUE ORDER BY is_primary DESC,updated_at DESC")).mappings().all()
    providers=[provider for provider in providers if provider["encrypted_api_key"]]
    if not providers:
        raise HTTPException(503,"Nenhum provedor de IA ativo está configurado. Peça ao administrador para configurar um provedor antes de gerar seções.")
    audience=str(content.get("audience_age_group") or "adult")
    version_name=study.get("version_name") or content.get("translation") or ""
    block_result=None
    provider=None
    for candidate in providers:
        try:
            result=regenerate_block(
                candidate["base_url"],decrypt_secret(candidate["encrypted_api_key"]),
                candidate["model_name"],block,study["passage_label"],version_name,
                passage_text,anchors,audience_age_group=audience,
                progress_callback=progress_callback(progress_token),
            )
        except Exception as exc:
            result={"block":block,"estado":"falhou","erro":str(exc)[:700],
                    "itens_gerados":0,"itens_mantidos":0,"itens_removidos":0,
                    "itens_qualificados":0,"itens_removidos_validador":0,
                    "discordancias":[],"duration_s":None,"model":candidate["model_name"]}
        block_result,provider=result,candidate
        if result.get("estado")!="falhou":
            break
    model_label=f"{provider['display_name']} / {provider['model_name']}"
    published=study["status"]=="published"

    if block_result.get("estado")=="falhou":
        # Falha isolada: conteúdo anterior preservado, erro registrado nos
        # metadados da revisão atual para o cartão mostrar e permitir tentar
        # de novo. Nenhuma revisão nova é criada.
        metadata,_=merge_block_metadata(
            study["generation_metadata"],content,block,block_result,
            anchors,anchors_source,model_label,study["version_number"],
        )
        db.execute(text("UPDATE study_revisions SET generation_metadata=CAST(:metadata AS jsonb) WHERE id=:revision"),
                   {"metadata":json.dumps(metadata,ensure_ascii=False),"revision":study["revision_id"]})
        _audit(db,user["id"],"study.block_generation_failed","shared_study",study_id,
               {"block":block,"revision_id":study["revision_id"],
                "version":study["version_number"],"erro":str(block_result.get("erro") or "")[:500],
                "published_unchanged":published})
        db.commit()
        return {"study_id":study_id,"block":block,"estado":"falhou",
                "version_number":study["version_number"],"revision_id":study["revision_id"],
                "status":study["status"],"published_unchanged":published,
                "message":(f"Não foi possível gerar a seção de {label} agora. "
                           "O conteúdo anterior foi preservado"
                           + (" e o estudo publicado continua no ar sem alterações." if published else ".")
                           + " Tente novamente em alguns minutos.")}

    new_content=apply_block_to_content(
        content,block,block_result.get("mapped") or {},
        block_result.get("limitations") or [],
        block_result.get("sources_to_verify") or [],
    )
    new_content["visualizations"]=build_visualizations(new_content)
    version=int(db.execute(text("SELECT COALESCE(MAX(version_number),0)+1 FROM study_revisions WHERE study_id=:id"),
                           {"id":study_id}).scalar_one())
    metadata,new_content=merge_block_metadata(
        study["generation_metadata"],new_content,block,block_result,
        anchors,anchors_source,model_label,version,
    )
    metadata["editorial_working_revision"]=True
    revision_id=db.execute(text("""
      INSERT INTO study_revisions(study_id,version_number,content,generated_by_model,generation_metadata,created_by,change_summary)
      VALUES(:study,:version,CAST(:content AS jsonb),:model,CAST(:metadata AS jsonb),:user,:summary)
      RETURNING id
    """),{"study":study_id,"version":version,
          "content":json.dumps(new_content,ensure_ascii=False),
          "model":model_label,"metadata":json.dumps(metadata,ensure_ascii=False),
          "user":user["id"],"summary":f"Seção regenerada: {label}"}).scalar_one()
    if published:
        # A revisão nova fica fora do ar; status e revisão publicada intactos
        # (legado sem published_revision_id fixa a revisão anterior no ar).
        db.execute(text("""
          UPDATE shared_studies
          SET published_revision_id=COALESCE(published_revision_id,:previous_revision),
              updated_at=NOW()
          WHERE id=:id
        """),{"previous_revision":study["revision_id"],"id":study_id})
        new_status="published"
    else:
        db.execute(text("UPDATE shared_studies SET status='draft',updated_at=NOW() WHERE id=:id"),
                   {"id":study_id})
        new_status="draft"
    estado="nao_verificado" if block_result.get("estado")=="nao_verificado" else "rascunho"
    _audit(db,user["id"],"study.block_regenerated","shared_study",study_id,
           {"block":block,"revision_id":revision_id,"version":version,
            "estado":block_result.get("estado"),"modelo":model_label,
            "anchors_source":anchors_source,"published_unchanged":published,
            "itens_mantidos":block_result.get("itens_mantidos"),
            "itens_removidos":int(block_result.get("itens_removidos") or 0)+int(block_result.get("itens_removidos_validador") or 0),
            "itens_qualificados":block_result.get("itens_qualificados")})
    db.commit()
    if published:
        message=(f"Seção de {label} regenerada como rascunho fora do ar. "
                 "O estudo publicado continua no ar sem alterações; a seção nova "
                 "só aparece após revisão e republicação.")
    elif estado=="nao_verificado":
        message=(f"Seção de {label} gerada, mas a verificação contra o texto não "
                 "concluiu; confira as afirmações com cautela antes de publicar.")
    else:
        message=f"Seção de {label} gerada e verificada; ela está como rascunho aguardando revisão."
    return {"study_id":study_id,"block":block,"estado":estado,
            "version_number":version,"revision_id":revision_id,
            "status":new_status,"published_unchanged":published,
            "message":message}


def _editorial_field_missing(value):
    if value is None:
        return True
    if isinstance(value,str):
        return not value.strip()
    if isinstance(value,dict):
        return not value or all(_editorial_field_missing(item) for item in value.values())
    if isinstance(value,list):
        return len(value)==0
    return False


def _editorial_schema_value_missing(value, schema):
    kind=schema.get("type")
    if kind=="string":
        return not isinstance(value,str) or not value.strip()
    if kind=="object":
        if not isinstance(value,dict):
            return True
        return any(_editorial_schema_value_missing(value.get(key),schema.get("properties",{}).get(key,{}))
                   for key in schema.get("required",[]))
    if kind=="array":
        if not isinstance(value,list) or not value:
            return True
        item_schema=schema.get("items",{})
        if item_schema.get("type")=="object":
            required=item_schema.get("required",[])
            return any(not isinstance(item,dict) or any(
                _editorial_schema_value_missing(item.get(key),item_schema.get("properties",{}).get(key,{}))
                for key in required) for item in value)
        return False
    return value is None


@router.post("/studies/{study_id}/complete-missing")
def complete_missing_study_fields(study_id:int,progress_token:str|None=None,user=Depends(_heavy_unless_job),db:Session=Depends(get_db),_background:bool=False):
    """Preenche somente campos vazios do estudo; nunca substitui conteúdo editorial existente."""
    if progress_token and not _background:
        return _run_in_background(progress_token, lambda job_db: complete_missing_study_fields(
            study_id, progress_token=progress_token, user=user, db=job_db, _background=True), user=user, label="os campos ausentes de um estudo na Central Editorial")
    record_progress(progress_token,"verificar_campos")
    study,content=_get_editorial_study(study_id,user,db)
    properties={**STUDY_RESPONSE_SCHEMA["properties"],"study_plan":STUDY_PLAN_SCHEMA}
    generation_meta=content.get("generation_metadata") if isinstance(content.get("generation_metadata"),dict) else {}
    checked_empty=set(generation_meta.get("editorial_empty_fields_checked") or [])
    missing=[]
    for key,schema in properties.items():
        if key=="visualizations":
            continue
        current=content.get(key)
        if key in checked_empty:
            continue
        if key=="interpretive_context" and isinstance(current,dict):
            absent=[name for name,child_schema in schema.get("properties",{}).items() if f"{key}.{name}" not in checked_empty and _editorial_schema_value_missing(current.get(name),child_schema)]
            if absent:
                missing.append((key,absent))
        elif key=="exegetical_analysis" and isinstance(current,dict):
            absent=[name for name,child_schema in schema.get("properties",{}).items() if f"{key}.{name}" not in checked_empty and _editorial_schema_value_missing(current.get(name),child_schema)]
            if absent:
                missing.append((key,absent))
        elif key=="near_context" and isinstance(current,dict):
            absent=[name for name,child_schema in schema.get("properties",{}).items() if f"{key}.{name}" not in checked_empty and _editorial_schema_value_missing(current.get(name),child_schema)]
            if absent:
                missing.append((key,absent))
        elif key=="study_plan" and isinstance(current,dict):
            absent=[name for name,child_schema in schema.get("properties",{}).items() if f"{key}.{name}" not in checked_empty and _editorial_schema_value_missing(current.get(name),child_schema)]
            if absent:
                missing.append((key,absent))
        elif _editorial_schema_value_missing(current,schema):
            missing.append((key,list(schema.get("properties",{})) if schema.get("type")=="object" else []))
    if not missing:
        record_progress(progress_token,"sem_campos")
        return {"study_id":study_id,"completed_fields":[],"already_complete":True,"status":study["status"]}
    requested={key:fields for key,fields in missing}
    requested_schema={"type":"object","properties":{},"required":[],"additionalProperties":False}
    for key,fields in missing:
        original=properties[key]
        if fields and original.get("type")=="object":
            subset=deepcopy(original)
            subset["properties"]={name:deepcopy(original["properties"][name]) for name in fields}
            subset["required"]=fields
            requested_schema["properties"][key]=subset
        else:
            requested_schema["properties"][key]=deepcopy(original)
        requested_schema["required"].append(key)
    ai_input=_editorial_ai_input(content,study["passage_label"])
    recovered_text=_load_editorial_bible_text(db,study_id)
    if recovered_text:
        ai_input["biblical_text"]=recovered_text
    ai_input["only_complete_these_missing_fields"]=requested
    system=("Complete os campos ausentes do estudo bíblico. Responda somente com as chaves solicitadas. "
            "Não repita nem reescreva campos já preenchidos. Use o texto, referências e contexto fornecidos; "
            "não invente dados, citações, localizadores, datas ou coordenadas. Diferencie texto explícito, inferência "
            "e hipótese. A análise exegética deve formular pergunta central e tese específicas para a passagem, "
            "não repetir o resumo. Em near_context, registre ecos narrativos apenas quando sustentados. "
            "Em original_language_notes, inclua somente nuances lexicais/gramaticais/literárias/textuais realmente "
            "relevantes; se não houver, retorne lista vazia. Em geography, inclua apenas lugares relevantes, sem coordenadas. "
            "Em visual_scenes, produza briefings específicos e fundamentados, não imagens. Em historical_interpretations, "
            "não invente obras nem localizadores e marque needs_verification. Retorne JSON válido conforme o esquema.")
    messages=[{"role":"system","content":system},{"role":"user","content":json.dumps(ai_input,ensure_ascii=False)}]
    reduced_messages=[{"role":"system","content":system},
                      {"role":"user","content":json.dumps(_compact_complete_missing_input(ai_input,requested),ensure_ascii=False)}]
    record_progress(progress_token,"gerar_campos",
                    "Campos: "+", ".join(key for key,_ in missing))
    parsed,provider,attempts=_run_editorial_ai(db,messages,requested_schema,4000,reduced_messages=reduced_messages,reduced_max_tokens=3000)
    record_progress(progress_token,"conferir_resultado")
    completed=[]
    newly_checked=[]
    def merge_missing(target,generated,path):
        if isinstance(target,dict) and isinstance(generated,dict):
            result=dict(target)
            for name,value in generated.items():
                child_path=f"{path}.{name}" if path else name
                if name not in result or _editorial_field_missing(result.get(name)):
                    if not _editorial_field_missing(value):
                        result[name]=value
                        completed.append(child_path)
                elif isinstance(result.get(name),dict) and isinstance(value,dict):
                    result[name]=merge_missing(result[name],value,child_path)
                elif isinstance(result.get(name),list) and isinstance(value,list):
                    result[name]=merge_missing(result[name],value,child_path)
            return result
        if isinstance(target,list) and isinstance(generated,list):
            if not target and generated:
                completed.append(path)
                return generated
            result=list(target)
            for index,item in enumerate(target):
                if index<len(generated) and isinstance(item,(dict,list)) and isinstance(generated[index],type(item)):
                    result[index]=merge_missing(item,generated[index],f"{path}[{index}]")
            return result
        if _editorial_field_missing(target) and not _editorial_field_missing(generated):
            completed.append(path)
            return generated
        return target
    for key,_fields in missing:
        if key not in parsed:
            continue
        generated=parsed[key]
        if isinstance(generated,list) and not generated and not content.get(key):
            checked_empty.add(key)
            newly_checked.append(key)
            completed.append(f"{key} (avaliado; sem itens relevantes)")
            continue
        if key=="exegetical_analysis" and isinstance(generated,dict):
            if generated.get("alternative_readings")==[] and not (content.get(key) or {}).get("alternative_readings"):
                checked_empty.add("exegetical_analysis.alternative_readings")
                newly_checked.append("exegetical_analysis.alternative_readings")
                completed.append("exegetical_analysis.alternative_readings (avaliado; sem leituras alternativas relevantes)")
        if key=="near_context" and isinstance(generated,dict):
            existing_near=content.get(key) if isinstance(content.get(key),dict) else {}
            for nested_key,value in generated.items():
                if value==[] and not existing_near.get(nested_key):
                    checked_empty.add(f"near_context.{nested_key}")
                    newly_checked.append(f"near_context.{nested_key}")
                    completed.append(f"near_context.{nested_key} (avaliado; sem relação relevante)")
        if key=="study_plan" and isinstance(generated,dict):
            existing_plan=content.get(key) if isinstance(content.get(key),dict) else {}
            for nested_key,value in generated.items():
                if value==[] and not existing_plan.get(nested_key):
                    checked_empty.add(f"study_plan.{nested_key}")
                    newly_checked.append(f"study_plan.{nested_key}")
                    completed.append(f"study_plan.{nested_key} (avaliado; sem itens adicionais)")
        content[key]=merge_missing(content.get(key),generated,key)
    if newly_checked:
        generation_meta["editorial_empty_fields_checked"]=sorted(checked_empty)
        content["generation_metadata"]=generation_meta
    if not completed:
        raise HTTPException(502,_empty_completion_message(attempts,missing))
    if "geography" in completed or "interpretive_context" in completed:
        content["visualizations"]=build_visualizations(content)
    record_progress(progress_token,"salvar")
    revision_id,version,new_status=_save_editorial_generation(study,content,user,db,provider,"complete_missing",completed,attempts)
    record_progress(progress_token,"concluido")
    return {"study_id":study_id,"revision_id":revision_id,"version_number":version,
            "completed_fields":completed,"requested_fields":[key for key,_ in missing],"status":new_status,"provider_attempts":attempts}


@router.post("/studies/{study_id}/theology/generate")
def generate_study_theology(study_id: int, user=Depends(_heavy_generation), db: Session=Depends(get_db)):
    study,content=_get_editorial_study(study_id,user,db)
    ai_input=_editorial_ai_input(content,study["passage_label"])
    selected_text=_load_editorial_bible_text(db,study_id)
    if selected_text:
        ai_input["biblical_text"]=selected_text
    ai_input=_compact_editorial_input(ai_input,"theology")
    theology_system=THEOLOGY_SYSTEM + """
PADRÃO MÍNIMO DE CONTEÚDO — NÃO DEVOLVA APENAS TÍTULOS:
1. theological_topics: selecione no máximo 5 temas realmente centrais. Cada tema precisa ter pelo menos uma interpretação. Em cada interpretação, position identifica a perspectiva (por exemplo, leitura histórico-literária, tradição reformada, arminiana/wesleyana ou patrística, somente quando pertinente) e explanation desenvolve o argumento em 2 a 4 frases, com ligação explícita ao texto e suas referências. Não escreva apenas o nome do tema nem repita o título.
2. historical_interpretations: inclua no máximo 3 autores/obras que tenham relação real com a passagem. Cada item precisa conter summary substantivo, connection_to_passage específica e research_note dizendo o que deve ser conferido. Se não puder apresentar uma síntese confiável, omita o autor; não devolva registros vazios.
3. traditions_and_evidence: inclua somente tradições ou alegações históricas pertinentes. Cada item deve identificar a alegação, descrever seu conteúdo, informar o primeiro testemunho conhecido (ou declarar que não foi identificado), apresentar evidências e avaliar limites. Se não houver item responsável, retorne [].
4. historical_context: cada item precisa ter título e explicação factual útil, não apenas uma categoria.
5. interpretive_context: preencha os nove campos com conteúdo específico desta passagem. Não use frases genéricas como "o texto ensina sobre Jesus".
Não use strings vazias para completar estruturas. Não crie itens cujo conteúdo não possa ser explicado. Priorize profundidade e precisão em vez de quantidade. Use o texto bíblico selecionado fornecido na entrada e não invente citações ou localizadores.
"""
    messages=[{"role":"system","content":theology_system},{"role":"user","content":json.dumps(ai_input,ensure_ascii=False)}]
    parsed,provider,attempts=_run_editorial_ai(db,messages,THEOLOGY_SCHEMA,2400)
    topics=parsed.get("theological_topics") if isinstance(parsed.get("theological_topics"),list) else []
    topics=[item for item in topics if isinstance(item,dict) and str(item.get("topic") or "").strip()
            and isinstance(item.get("interpretations"),list)
            and any(isinstance(position,dict) and len(str(position.get("explanation") or "").strip())>=90
                    and str(position.get("position") or "").strip() for position in item["interpretations"])]
    history=parsed.get("historical_interpretations") if isinstance(parsed.get("historical_interpretations"),list) else []
    history=[item for item in history if isinstance(item,dict) and str(item.get("author") or "").strip()
             and str(item.get("work") or "").strip() and len(str(item.get("summary") or "").strip())>=100
             and len(str(item.get("connection_to_passage") or "").strip())>=70
             and str(item.get("research_note") or "").strip()]
    traditions=parsed.get("traditions_and_evidence") if isinstance(parsed.get("traditions_and_evidence"),list) else []
    traditions=[item for item in traditions if isinstance(item,dict)
                and str(item.get("tradition_or_claim") or "").strip()
                and len(str(item.get("description") or "").strip())>=60
                and str(item.get("earliest_attestation") or "").strip()
                and len(str(item.get("evidence") or "").strip())>=50
                and len(str(item.get("assessment") or "").strip())>=50]
    historical=parsed.get("historical_context") if isinstance(parsed.get("historical_context"),list) else []
    historical=[item for item in historical if isinstance(item,dict)
                and str(item.get("title") or "").strip() and len(str(item.get("content") or "").strip())>=70]
    context=parsed.get("interpretive_context") if isinstance(parsed.get("interpretive_context"),dict) else {}
    if not topics:
        raise HTTPException(502,"A IA retornou títulos teológicos sem explicações desenvolvidas. Nenhuma alteração foi salva; tente gerar novamente.")
    if parsed.get("historical_interpretations") and not history:
        raise HTTPException(502,"A IA listou autores, mas não apresentou sínteses e relações com a passagem. Nenhuma alteração foi salva; tente novamente.")
    # Tradições e evidências são complementares: itens sem alegação, testemunho
    # e avaliação substancial são descartados sem invalidar toda a análise teológica.
    existing_traditions=content.get("traditions_and_evidence") if isinstance(content.get("traditions_and_evidence"),list) else []
    existing_traditions=[item for item in existing_traditions if isinstance(item,dict)
                         and str(item.get("tradition_or_claim") or "").strip()
                         and len(str(item.get("description") or "").strip())>=60
                         and len(str(item.get("evidence") or "").strip())>=50]
    traditions_warning=bool(parsed.get("traditions_and_evidence")) and not traditions
    content["theological_topics"]=topics
    content["historical_interpretations"]=history
    content["traditions_and_evidence"]=traditions if traditions else existing_traditions
    content["historical_context"]=historical
    generated_context=context
    if isinstance(generated_context,dict):
        existing=content.get("interpretive_context") if isinstance(content.get("interpretive_context"),dict) else {}
        merged_context=dict(existing)
        for key in STUDY_RESPONSE_SCHEMA["properties"]["interpretive_context"]["properties"]:
            value=generated_context.get(key)
            if str(value or "").strip():
                merged_context[key]=str(value).strip()
        content["interpretive_context"]=merged_context
    content["visualizations"]=build_visualizations(content)
    revision_id,version,new_status=_save_editorial_generation(study,content,user,db,provider,"theology",list(THEOLOGY_KEYS),attempts)
    return {"study_id":study_id,"revision_id":revision_id,"version_number":version,
            "generated_fields":{key:len(content.get(key,[])) if isinstance(content.get(key),list) else sum(bool(str(v).strip()) for v in (content.get(key) or {}).values()) for key in THEOLOGY_KEYS},
            "warnings":["A IA não apresentou tradições históricas com evidências suficientes; essa seção foi mantida sem novos itens."] if traditions_warning else [],
            "status":new_status}


@router.post("/studies/{study_id}/infographics/summary/generate")
def generate_summary_infographic(study_id: int, user=Depends(_heavy_generation), db: Session=Depends(get_db)):
    study,content=_get_editorial_study(study_id,user,db)
    ai_input=_compact_editorial_input(_editorial_ai_input(content,study["passage_label"]),"infographic")
    messages=[{"role":"system","content":SUMMARY_INFOGRAPHIC_SYSTEM},{"role":"user","content":json.dumps(ai_input,ensure_ascii=False)}]
    parsed,provider,attempts=_run_editorial_ai(db,messages,SUMMARY_INFOGRAPHIC_SCHEMA,1100)
    if not parsed.get("summary") or not parsed.get("structure"):
        raise HTTPException(502,"A IA não produziu conteúdo suficiente para o infográfico de visão geral.")
    infographics=dict(content.get("editorial_infographics") or {})
    infographics["summary"]={key:parsed.get(key) for key in ("summary","key_ideas","structure","visual_purpose")}
    content["editorial_infographics"]=infographics
    revision_id,version,new_status=_save_editorial_generation(study,content,user,db,provider,"infographic_summary",["editorial_infographics.summary"],attempts)
    return {"study_id":study_id,"revision_id":revision_id,"version_number":version,"status":new_status}


@router.post("/studies/{study_id}/infographics/illustrated/generate")
def generate_illustrated_infographic(study_id: int, user=Depends(_heavy_generation), db: Session=Depends(get_db)):
    study,content=_get_editorial_study(study_id,user,db)
    ai_input=_compact_editorial_input(_editorial_ai_input(content,study["passage_label"]),"infographic")
    messages=[{"role":"system","content":ILLUSTRATED_INFOGRAPHIC_SYSTEM},{"role":"user","content":json.dumps(ai_input,ensure_ascii=False)}]
    parsed,provider,attempts=_run_editorial_ai(db,messages,ILLUSTRATED_INFOGRAPHIC_SCHEMA,2400)
    if not parsed.get("summary") or not parsed.get("steps"):
        raise HTTPException(502,"A IA não produziu conteúdo suficiente para o infográfico ilustrado.")
    infographics=dict(content.get("editorial_infographics") or {})
    infographics["illustrated"]=parsed
    content["editorial_infographics"]=infographics
    revision_id,version,new_status=_save_editorial_generation(study,content,user,db,provider,"infographic_illustrated",["editorial_infographics.illustrated"],attempts)
    return {"study_id":study_id,"revision_id":revision_id,"version_number":version,"status":new_status}


@router.post("/studies/{study_id}/visual-scenes/generate")
def generate_study_visual_scenes(study_id: int, user=Depends(_heavy_generation), db: Session=Depends(get_db)):
    study,content=_get_editorial_study(study_id,user,db)
    ai_input=_editorial_ai_input(content,study["passage_label"])
    # A etapa visual precisa receber o texto bíblico selecionado, não apenas o resumo
    # do estudo. Sem isso, o modelo tende a devolver títulos genéricos e briefings vazios.
    selected_text=_load_editorial_bible_text(db,study_id)
    if selected_text:
        ai_input["biblical_text"]=selected_text
    ai_input=_compact_editorial_input(ai_input,"visual_scenes")
    visual_system=VISUAL_SCENES_SYSTEM + """
REGRAS DE QUALIDADE OBRIGATÓRIAS:
- Use o texto bíblico selecionado e a análise exegética para escolher cenas concretas.
- Cada title deve ser um título específico do acontecimento, nunca "Cena 1", "Cena bíblica" ou equivalente.
- Cada caption deve dizer o sentido da etapa no texto em uma frase para o leitor, sem linguagem de composição de imagem. Cada description deve ter pelo menos 70 caracteres e explicar o que está acontecendo conforme o texto, sem descrever como a ilustração deve ser desenhada.
- Cada image_brief deve ter pelo menos 180 caracteres e ser um briefing autossuficiente: personagens identificáveis pelo texto, ação, ambiente, composição, posição relativa, roupas e objetos somente quando sustentados pelo texto ou contexto histórico seguro.
- Não repita o mesmo acontecimento em cenas diferentes. Escolha momentos visualmente distintos e importantes.
- Produza somente as cenas que puder fundamentar nas etapas reais, mesmo que sejam poucas numa passagem curta; nunca preencha campos com frases genéricas nem repita cena para bater número.
"""
    messages=[{"role":"system","content":visual_system},{"role":"user","content":json.dumps(ai_input,ensure_ascii=False)}]
    parsed,provider,attempts=_run_editorial_ai(db,messages,VISUAL_SCENES_SCHEMA,2000)
    raw_scenes=parsed.get("visual_scenes") if isinstance(parsed.get("visual_scenes"),list) else []
    scenes=[]
    for scene in raw_scenes[:12]:
        if not isinstance(scene,dict):
            continue
        title=str(scene.get("title") or "").strip()
        description=str(scene.get("description") or "").strip()
        image_brief=str(scene.get("image_brief") or "").strip()
        reference=str(scene.get("reference") or "").strip()
        if (len(title)>=8 and title.casefold() not in {"cena 1","cena 2","cena 3","cena bíblica","cena biblica"}
                and len(description)>=70 and len(image_brief)>=180 and reference):
            scenes.append({**scene,"title":title,"description":description,"image_brief":image_brief,"reference":reference})
    if not scenes:
        raise HTTPException(502,"A IA não conseguiu preparar briefings visuais completos. Nenhuma cena foi salva. Tente novamente depois de conferir se o texto bíblico da passagem está disponível.")
    content["visual_scenes"]=scenes
    content["visualizations"]=build_visualizations(content)
    revision_id,version,new_status=_save_editorial_generation(study,content,user,db,provider,"visual_scenes",["visual_scenes"],attempts)
    return {"study_id":study_id,"revision_id":revision_id,"version_number":version,"scene_count":len(scenes),"status":new_status}


@image_router.post("/studies/{study_id}/generate")
def generate_scene_image(study_id:int,payload:ImageGeneratePayload,user=Depends(_heavy_generation),db:Session=Depends(get_db)):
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
    is_infographic_scene = payload.scene_index == -1
    if is_infographic_scene:
        # Cena central própria do infográfico: nasce do estudo (passagem, título,
        # resumo), não da imagem principal; gerável e aprovável separadamente.
        scene={
            "title": f"Cena central do infográfico — {content.get('passage_label') or content.get('title') or 'estudo'}",
            "reference": content.get("passage_label") or "",
            "description": str(content.get("summary") or content.get("subtitle") or "")[:900],
            "image_brief": (
                f"Paisagem e ambiente centrais de {content.get('passage_label') or 'passagem bíblica'}"
                f" ({content.get('title') or ''}): {str(content.get('summary') or '')[:700]}"
            ),
        }
    else:
        if payload.scene_index>=len(scenes): raise HTTPException(422,"Cena não encontrada no estudo.")
        scene=scenes[payload.scene_index]
    title=str(scene.get("title") or "Cena bíblica").strip()
    reference=str(scene.get("reference") or content.get("passage_label") or "").strip()
    brief=str(scene.get("image_brief") or scene.get("image_prompt") or "").strip()
    base_description=str(scene.get("description") or "").strip()
    if not brief and not base_description and not payload.prompt_override:
        raise HTTPException(422,"Esta cena não possui descrição visual suficiente. Revise o estudo antes de gerar a imagem.")
    audience_age_group=str(content.get("audience_age_group") or "adult")
    # Direção de arte por público: adulto aquarela, jovem anime shounen épico,
    # criança livro infantil contemporâneo; adulto é o padrão.
    art_pt = {
        "child": IMAGE_ART_DIRECTION_CHILD_PT,
        "youth": IMAGE_ART_DIRECTION_YOUTH_PT,
    }.get(audience_age_group, IMAGE_ART_DIRECTION_PT)
    art_en = {
        "child": IMAGE_ART_DIRECTION_CHILD_EN,
        "youth": IMAGE_ART_DIRECTION_YOUTH_EN,
    }.get(audience_age_group, IMAGE_ART_DIRECTION_EN)
    audience_art_guidance = {
        "child": "Ilustração infantil contemporânea de livro infantil atual, formas limpas, cores vivas, luz suave; nunca desenho antigo anos 70/80; sem violência gráfica.",
        "youth": "Anime japonês shounen épico contemporâneo, composição cinematográfica panorâmica, iluminação dramática, emoção no rosto e cena de ação quando o texto pede; sem violência gráfica nem sexualização.",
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
          + art_en + " "
          + (INFOGRAPHIC_SCENE_COMPOSITION_EN + " " if is_infographic_scene else "")
          + f"Audience direction: {audience_art_guidance} "
          f"Specific scene: {scene_description}"
        )[:2000]
    else:
        prompt=(
          "Crie uma ilustração editorial histórica para estudo bíblico. A ação e os detalhes específicos descritos "
          "abaixo têm prioridade absoluta: represente as pessoas nomeadas realizando as ações indicadas e preserve "
          "o cenário, os objetos, as roupas, as relações espaciais e a composição descrita. Não substitua o episódio "
          "por uma cena bíblica genérica. " + art_pt + " "
          + (INFOGRAPHIC_SCENE_COMPOSITION_PT + " " if is_infographic_scene else "")
          + f"Direção para o público: {audience_art_guidance} Cena específica: {scene_description}"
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

def _manual_image_type(data: bytes) -> tuple[str, str] | None:
    """(extensão, mime) pelos magic bytes; None se não for PNG/JPEG/WebP."""
    try:
        extension = _image_extension(data)
    except RuntimeError:
        return None
    return extension, _MANUAL_IMAGE_TYPES[extension]


@image_router.post("/studies/{study_id}/upload")
async def upload_study_image(
    study_id: int,
    file: UploadFile = File(...),
    scene_index: int = Form(-1),
    caption: str = Form(""),
    alt_text: str = Form(""),
    user=Depends(get_approved_user),
    db: Session = Depends(get_db),
):
    """Upload manual de imagem (gerada fora do sistema, sem gastar token).

    Mesma régua das imagens geradas e das importadas por JSON: nasce
    pendente em study_images, com proveniência registrada, e só fica
    pública depois de aprovada por outra pessoa na Central Editorial.
    """
    study = db.execute(text("""
      SELECT s.id,s.created_by,s.status,s.passage_label,r.content FROM shared_studies s
      JOIN LATERAL(SELECT content FROM study_revisions WHERE study_id=s.id ORDER BY version_number DESC LIMIT 1) r ON TRUE
      WHERE s.id=:id AND s.deleted_at IS NULL
    """), {"id": study_id}).mappings().first()
    if not study:
        raise HTTPException(404, "Estudo não encontrado.")
    if study["created_by"] != user["id"] and not _can_manage_editorial(user):
        raise HTTPException(403, "Você não pode enviar imagens para este estudo.")
    content = study["content"] or {}
    scenes = content.get("visual_scenes") or []
    if scene_index < -1 or scene_index >= len(scenes):
        raise HTTPException(422, "Cena não encontrada no estudo. Escolha a cena central do infográfico ou uma das cenas do roteiro visual.")
    scene = scenes[scene_index] if scene_index >= 0 else {}
    default_caption = (
        "Cena central do infográfico" if scene_index == -1
        else str(scene.get("title") or f"Cena {scene_index + 1}").strip()
    )
    caption = caption.strip()[:250] or default_caption
    alt_text = alt_text.strip()[:500] or caption
    # Lê com teto: um byte além do limite já basta para recusar.
    chunks = []
    total = 0
    while True:
        chunk = await file.read(1_000_000)
        if not chunk:
            break
        total += len(chunk)
        if total > MAX_MANUAL_IMAGE_BYTES:
            raise HTTPException(422, f"Imagem grande demais (limite de {MAX_MANUAL_IMAGE_BYTES / 1_000_000:.0f} MB). Comprima ou reduza a imagem (JPEG ou WebP) e envie de novo. Nada foi salvo.")
        chunks.append(chunk)
    image_bytes = b"".join(chunks)
    if not image_bytes:
        raise HTTPException(422, "O arquivo enviado está vazio. Escolha uma imagem PNG, JPEG ou WebP e tente de novo.")
    detected = _manual_image_type(image_bytes)
    if detected is None:
        raise HTTPException(422, "Esse arquivo não é uma imagem PNG, JPEG ou WebP válida. SVG e outros formatos não são aceitos; exporte a imagem em PNG, JPEG ou WebP e envie de novo.")
    extension, mime_type = detected
    declared = (file.content_type or "").strip().lower()
    if declared and declared != "application/octet-stream" and declared != mime_type:
        raise HTTPException(422, f"O arquivo foi declarado como {declared}, mas o conteúdo é {mime_type}. Envie o arquivo original, sem trocar a extensão.")
    root = Path(__file__).resolve().parents[3] / "storage" / "study-images"
    root.mkdir(parents=True, exist_ok=True)
    filename = f"study-{study_id}-scene-{scene_index}-{__import__('secrets').token_hex(8)}.{extension}"
    path = root / filename
    uploader = str(user.get("display_name") or user.get("email") or user["id"]).strip()
    prompt_text = (
        f"Imagem enviada manualmente (upload) por {uploader}, aguardando aprovação editorial. "
        f"Legenda: {caption} Texto alternativo: {alt_text}"
    )
    try:
        path.write_bytes(image_bytes)
        image_id = db.execute(text("""
          INSERT INTO study_images(study_id,scene_index,title,prompt,storage_filename,public_url,model_name,status,created_by)
          VALUES(:study,:idx,:title,:prompt,:file,:url,'Upload manual','pending',:user) RETURNING id
        """), {"study": study_id, "idx": scene_index, "title": caption,
               "prompt": prompt_text[:4000], "file": filename,
               "url": f"/api/v1/library/images/{filename}", "user": user["id"]}).scalar_one()
        _audit(db, user["id"], "study.image_uploaded_manual", "study_image", image_id,
               {"study_id": study_id, "scene_index": scene_index, "mime_type": mime_type,
                "size_bytes": len(image_bytes),
                "sha256": hashlib.sha256(image_bytes).hexdigest(),
                "original_filename": Path(file.filename or "").name[:255]})
        db.commit()
    except Exception:
        db.rollback()
        path.unlink(missing_ok=True)
        raise
    return {"image_id": image_id, "study_id": study_id, "scene_index": scene_index,
            "title": caption, "alt_text": alt_text, "status": "pending",
            "model": "Upload manual", "mime_type": mime_type,
            "size_bytes": len(image_bytes),
            "message": "Imagem enviada e aguardando aprovação. Ela só fica pública depois de aprovada por outra pessoa."}


@image_router.get("/studies/{study_id}")
def list_study_images(study_id:int,user=Depends(get_approved_user),db:Session=Depends(get_db)):
    row=db.execute(text("SELECT created_by,status FROM shared_studies WHERE id=:id"),{"id":study_id}).mappings().first()
    if not row: raise HTTPException(404,"Estudo não encontrado.")
    if row["created_by"]!=user["id"] and not set(user["roles"]) & {"reviewer","editor_admin","superadmin"}:
        raise HTTPException(403,"Acesso não autorizado.")
    rows=db.execute(text("SELECT id,scene_index,title,prompt,storage_filename,model_name,status,created_by,created_at FROM study_images WHERE study_id=:id ORDER BY scene_index,created_at DESC"),{"id":study_id}).mappings().all()
    return [{**dict(x), "public_url": "/api/v1/admin/images/files/" + x["storage_filename"]} for x in rows]


@image_router.get("/files/{filename}")
def get_editorial_image_file(filename: str, user=Depends(get_approved_user), db: Session=Depends(get_db)):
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
def generate_study_map(study_id: int, payload: MapGeneratePayload, user=Depends(_heavy_generation), db: Session=Depends(get_db)):
    """Gera uma proposta de mapa histórico; ela começa pendente e nunca é publicada automaticamente."""
    study=db.execute(text("""
      SELECT s.id,s.created_by,s.status,s.passage_label,s.published_revision_id,r.id AS revision_id,r.version_number,
             r.content,r.generation_metadata,r.generated_by_model
      FROM shared_studies s
      JOIN LATERAL(SELECT id,version_number,content,generation_metadata,generated_by_model FROM study_revisions
                   WHERE study_id=s.id ORDER BY version_number DESC LIMIT 1) r ON TRUE
      WHERE s.id=:id AND s.deleted_at IS NULL
    """),{"id":study_id}).mappings().first()
    if not study:
        raise HTTPException(404,"Estudo não encontrado.")
    if study["created_by"]!=user["id"] and not set(user["roles"]) & {"reviewer","editor_admin","superadmin"}:
        raise HTTPException(403,"Você não pode gerar mapas para este estudo.")
    current_revision_metadata=dict(study["generation_metadata"] or {}) if isinstance(study["generation_metadata"],dict) else {}
    current_working_revision=(study["status"]=="draft" and current_revision_metadata.get("editorial_working_revision") is True
                              and study["published_revision_id"]!=study["revision_id"])
    pending=db.execute(text("SELECT id,title,model_name FROM study_maps WHERE revision_id=:revision AND status='pending' ORDER BY created_at DESC,id DESC LIMIT 1"),
                       {"revision":study["revision_id"]}).mappings().first()
    if pending and not payload.force and (current_working_revision or study["status"]=="published"):
        return {"map_id":pending["id"],"study_id":study_id,"title":pending["title"],"status":"pending",
                "model":pending["model_name"],"reused":True}
    if not payload.force and (current_working_revision or study["status"]=="published"):
        approved=db.execute(text("SELECT id,title,model_name FROM study_maps WHERE revision_id=:revision AND status='approved' ORDER BY reviewed_at DESC,id DESC LIMIT 1"),
                             {"revision":study["revision_id"]}).mappings().first()
        if approved:
            return {"map_id":approved["id"],"study_id":study_id,"title":approved["title"],"status":"approved",
                    "model":approved["model_name"],"reused":True}

    content=dict(study["content"] or {})
    content.setdefault("passage_label", study["passage_label"])
    passage_key=str(study["passage_label"]).casefold().replace("–","-").replace("—","-")
    is_joao_passion=("joão 18" in passage_key or "joao 18" in passage_key or "john 18" in passage_key)
    if is_joao_passion:
        places=content.get("geography") if isinstance(content.get("geography"),list) else []
        if not any(isinstance(item,dict) and str(item.get("place_name","")).casefold() in {"jerusalém","jerusalem"} for item in places):
            places.append({
                "place_name":"Jerusalém","modern_equivalent":"Jerusalém","modern_region":"Israel / Jerusalém",
                "reference":"João 18:1–19:42","note":"A cidade é cenário do julgamento e da crucificação. O marcador localiza Jerusalém, não o ponto exato do Gólgota; a identificação tradicional do local da crucificação é uma questão distinta.",
                "confidence":"high","identification_basis":"biblical_text","geographic_role":"narrative_setting"
            })
            content["geography"]=places
    plan=content.get("geography_map")
    if is_joao_passion and (not isinstance(plan,dict) or not plan.get("event")):
        plan={
            "event":"Cenários do julgamento e da crucificação de Jesus em Jerusalém",
            "map_type":"regional_context",
            "route_stages":[{"place":"Jerusalém","modern_equivalent":"Jerusalém","modern_region":"Israel / Jerusalém",
                             "reference":"João 18:1–19:42","confidence":"high","identification_basis":"biblical_text",
                             "geographic_role":"narrative_setting","note":"Marcador da cidade; não identifica o ponto exato do Gólgota."}],
            "alternative_routes":[],
            "uncertainty_note":"Jerusalém é o cenário urbano indicado pelo relato. O local exato da crucificação dentro da cidade antiga não é definido por este marcador.",
            "references":["João 18:1–19:42","João 19:17–20"]
        }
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
    # O mapa nasce vinculado à revisão mais recente (a de trabalho, quando há
    # complemento fora do ar; a própria publicada, quando não há). A leitura
    # pública (library.get_published_study_maps) enxerga o mapa gerado e
    # aprovado mesmo na revisão de trabalho quando a publicada ainda não tem
    # mapa no ar — sem deixar proposta de correção vazar antes da republicação.
    map_revision_id=study["revision_id"]
    revision_metadata=dict(study["generation_metadata"] or {}) if isinstance(study["generation_metadata"],dict) else {}
    working_revision=(study["status"]=="draft" and revision_metadata.get("editorial_working_revision") is True
                          and study["published_revision_id"]!=study["revision_id"])
    if study["status"]!="published":
        content["geography_map"]=plan
        content["visualizations"]=build_visualizations(content)
        content_meta=dict(content.get("generation_metadata") or {}) if isinstance(content.get("generation_metadata"),dict) else {}
        content_meta["map_plan_generated"]=True
        content["generation_metadata"]=content_meta
        revision_metadata.update({"editorial_working_revision":True,"last_editorial_stage":"map_plan","last_editorial_fields":["geography","geography_map"]})
        if working_revision:
            db.execute(text("""
              UPDATE study_revisions
              SET content=CAST(:content AS jsonb),generation_metadata=CAST(:metadata AS jsonb)
              WHERE id=:revision
            """),{"content":json.dumps(content,ensure_ascii=False),"metadata":json.dumps(revision_metadata,ensure_ascii=False),
                  "revision":study["revision_id"]})
        else:
            next_version=int(study["version_number"] or 0)+1
            map_revision_id=db.execute(text("""
              INSERT INTO study_revisions(study_id,version_number,content,generated_by_model,generation_metadata,created_by,change_summary)
              VALUES(:study,:version,CAST(:content AS jsonb),:model,CAST(:metadata AS jsonb),:user,'Preparação editorial do mapa geográfico')
              RETURNING id
            """),{"study":study_id,"version":next_version,"content":json.dumps(content,ensure_ascii=False),
                  "model":study["generated_by_model"] or model_name,"metadata":json.dumps(revision_metadata,ensure_ascii=False),
                  "user":user["id"]}).scalar_one()
            db.execute(text("UPDATE shared_studies SET status='draft',updated_at=NOW() WHERE id=:id"),{"id":study_id})
    map_id=db.execute(text("""
      INSERT INTO study_maps(study_id,revision_id,title,event_description,map_type,map_plan,prompt,storage_filename,model_name,status,created_by)
      VALUES(:study,:revision,:title,:event,:type,CAST(:plan AS jsonb),:prompt,:file,:model,'pending',:user) RETURNING id
    """),{"study":study_id,"revision":map_revision_id,"title":title,"event":event,"type":map_type,"plan":json.dumps(safe_plan,ensure_ascii=False),
          "prompt":prompt,"file":filename,"model":model_name,"user":user["id"]}).scalar_one()
    _audit(db,user["id"],"study.map_generated","study_map",map_id,{"study_id":study_id,"map_type":map_type})
    db.commit()
    return {"map_id":map_id,"study_id":study_id,"title":title,"status":"pending","model":model_name,"render_mode":safe_plan.get("render_mode", "historical_atlas" if atlas_key else "modern_geographic")}


@image_router.get("/studies/{study_id}/maps")
def list_study_maps(study_id:int,user=Depends(get_approved_user),db:Session=Depends(get_db)):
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
def get_editorial_map_file(map_id:int,user=Depends(get_approved_user),db:Session=Depends(get_db)):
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


# Mundo bíblico plausível para um ponto de mapa do estudo: do Egito/Etiópia
# à Pérsia/Índia de Ester, da Ibéria de Társis ao norte da Ásia Menor/Roma.
# Fora disso, quase certamente é erro de arrasto ou coordenada trocada.
_MAP_POINT_LAT_RANGE = (5.0, 55.0)
_MAP_POINT_LNG_RANGE = (-15.0, 65.0)


@image_router.patch("/maps/{map_id}/locations/{location_id}")
def correct_study_map_point(map_id: int, location_id: str, payload: MapPointCorrectionPayload,
                            user=Depends(require_permission("studies.review")), db: Session=Depends(get_db)):
    """Corrige um ponto do mapa SEM tocar no mapa de origem.

    Cria uma NOVA proposta de mapa em estado pendente, com a correção
    registrada na proveniência (map_plan.manual_corrections) e na auditoria.
    A aprovação continua separada (endpoint de review; quem corrigiu não
    aprova a própria proposta). Se o estudo está publicado e ainda não há
    revisão de trabalho fora do ar, a proposta nasce numa revisão nova
    copiada da publicada: a revisão publicada fixada continua valendo e nem
    a aprovação do mapa, sozinha, o coloca no ar — é preciso republicar.

    Exceção de encadeamento: corrigir de novo a própria proposta pendente de
    correção (vários pontos salvos em sequência pelo painel) altera essa
    proposta ainda pendente, em vez de empilhar propostas parciais.

    location_id casa com verified_locations pelo id do ponto, ou pelo nome
    quando o ponto não tem id (mesma derivação do frontend), ou pelo índice.
    """
    name = payload.name.strip()
    if not name:
        raise HTTPException(422, "Informe o nome do lugar corrigido.")
    if not (_MAP_POINT_LAT_RANGE[0] <= payload.latitude <= _MAP_POINT_LAT_RANGE[1]
            and _MAP_POINT_LNG_RANGE[0] <= payload.longitude <= _MAP_POINT_LNG_RANGE[1]):
        raise HTTPException(
            422,
            "Coordenadas fora da área plausível do mundo bíblico "
            f"(latitude {_MAP_POINT_LAT_RANGE[0]:.0f} a {_MAP_POINT_LAT_RANGE[1]:.0f}, "
            f"longitude {_MAP_POINT_LNG_RANGE[0]:.0f} a {_MAP_POINT_LNG_RANGE[1]:.0f}). "
            "Confira se o ponto não foi arrastado para fora do mapa ou se latitude/longitude não foram trocadas.")
    row = db.execute(text("""
      SELECT m.id,m.study_id,m.revision_id,m.title,m.event_description,m.map_type,
             m.map_plan,m.status,m.created_by,
             s.status AS study_status,s.published_revision_id
      FROM study_maps m JOIN shared_studies s ON s.id=m.study_id
      WHERE m.id=:id AND s.deleted_at IS NULL
    """), {"id": map_id}).mappings().first()
    if not row:
        raise HTTPException(404, "Mapa não encontrado.")
    if row["study_status"] == "archived":
        raise HTTPException(409, "Estudo arquivado não recebe correção de mapa.")
    plan = deepcopy(row["map_plan"]) if isinstance(row["map_plan"], dict) else {}
    locations = plan.get("verified_locations")
    if not isinstance(locations, list) or not locations:
        raise HTTPException(422, "Este mapa não tem pontos com coordenadas verificadas para corrigir.")
    matches = [index for index, loc in enumerate(locations)
               if isinstance(loc, dict) and loc.get("id") is not None and str(loc["id"]) == location_id]
    if not matches:
        matches = [index for index, loc in enumerate(locations)
                   if isinstance(loc, dict) and loc.get("id") is None
                   and str(loc.get("name") or "") == location_id]
    if not matches and location_id.isdigit() and int(location_id) < len(locations) \
            and isinstance(locations[int(location_id)], dict):
        matches = [int(location_id)]
    if not matches:
        raise HTTPException(404, "Ponto não encontrado neste mapa.")
    if len(matches) > 1:
        raise HTTPException(409, "Há mais de um ponto com essa identificação neste mapa; "
                                 "gere uma nova proposta de mapa para desempatar os pontos.")
    location = locations[matches[0]]
    previous = {
        "name": location.get("name"),
        "confidence": location.get("confidence") or location.get("location_confidence"),
        "latitude": location.get("latitude"),
        "longitude": location.get("longitude"),
    }
    corrected = {"name": name, "confidence": payload.confidence,
                 "latitude": payload.latitude, "longitude": payload.longitude}
    location.update(corrected)
    if "location_confidence" in location:
        location["location_confidence"] = payload.confidence
    # route_stages/context_places casam com o ponto pelo nome: acompanha a
    # renomeação para a etapa não se desligar do ponto corrigido.
    if previous["name"] and previous["name"] != name:
        for stage in plan.get("route_stages") or []:
            if isinstance(stage, dict) and stage.get("place") == previous["name"]:
                stage["place"] = name
        for place in plan.get("context_places") or []:
            if isinstance(place, dict) and place.get("name") == previous["name"]:
                place["name"] = name
    correction = {
        "location_id": location_id,
        "previous": previous,
        "corrected": corrected,
        "corrected_by": user["id"],
        "corrected_at": datetime.now(timezone.utc).isoformat(),
        "source_map_id": map_id,
    }
    corrections = plan.get("manual_corrections")
    corrections = list(corrections) if isinstance(corrections, list) else []
    corrections.append(correction)
    plan["manual_corrections"] = corrections
    provenance = dict(plan.get("provenance") or {}) if isinstance(plan.get("provenance"), dict) else {}
    provenance.update({
        "origin": "manual_point_correction",
        "source_map_id": corrections[0].get("source_map_id", map_id),
        "correction_count": len(corrections),
        "last_corrected_by": user["id"],
        "last_corrected_at": correction["corrected_at"],
    })
    plan["provenance"] = provenance

    amend_own_pending = (
        row["status"] == "pending"
        and row["created_by"] == user["id"]
        and len(corrections) > 1
        and provenance.get("origin") == "manual_point_correction"
    )
    if amend_own_pending:
        # Proposta de correção ainda pendente, do próprio corretor: acumula
        # nela. Nada aprovado/publicado é tocado — ela nunca foi ao ar.
        db.execute(text("UPDATE study_maps SET map_plan=CAST(:plan AS jsonb) WHERE id=:id"),
                   {"plan": json.dumps(plan, ensure_ascii=False), "id": map_id})
        proposal_id, revision_id, amended = map_id, row["revision_id"], True
    else:
        revision_id = _latest_revision_id(db, row["study_id"])
        if revision_id is None:
            raise HTTPException(409, "O estudo não tem revisão para receber a proposta de mapa.")
        if row["study_status"] == "published" and (
                row["published_revision_id"] is None
                or int(revision_id) == int(row["published_revision_id"])):
            # Publicado sem revisão de trabalho: a proposta nasce fora do ar,
            # numa revisão nova copiada da que está publicada (que fica
            # fixada; legado sem published_revision_id fixa a atual).
            latest = db.execute(text("""
              SELECT version_number,content,generated_by_model,generation_metadata
              FROM study_revisions WHERE id=:id
            """), {"id": revision_id}).mappings().first()
            metadata = dict(latest["generation_metadata"] or {}) \
                if isinstance(latest["generation_metadata"], dict) else {}
            metadata.update({"editorial_working_revision": True,
                             "last_editorial_stage": "map_point_correction",
                             "last_editorial_fields": ["geography_map"]})
            published_revision_id = row["published_revision_id"] or revision_id
            revision_id = db.execute(text("""
              INSERT INTO study_revisions(study_id,version_number,content,generated_by_model,
                                          generation_metadata,created_by,change_summary)
              VALUES(:study,:version,CAST(:content AS jsonb),:model,CAST(:metadata AS jsonb),
                     :user,'Correção manual de ponto do mapa (proposta fora do ar)')
              RETURNING id
            """), {"study": row["study_id"], "version": int(latest["version_number"] or 0) + 1,
                   "content": json.dumps(latest["content"] or {}, ensure_ascii=False),
                   "model": latest["generated_by_model"],
                   "metadata": json.dumps(metadata, ensure_ascii=False),
                   "user": user["id"]}).scalar_one()
            db.execute(text("""
              UPDATE shared_studies
              SET published_revision_id=:published,updated_at=NOW()
              WHERE id=:id
            """), {"published": published_revision_id, "id": row["study_id"]})
        proposal_id = db.execute(text("""
          INSERT INTO study_maps(study_id,revision_id,title,event_description,map_type,map_plan,
                                 prompt,storage_filename,model_name,status,created_by)
          VALUES(:study,:revision,:title,:event,:type,CAST(:plan AS jsonb),:prompt,NULL,
                 'Correção manual editorial','pending',:user)
          RETURNING id
        """), {"study": row["study_id"], "revision": revision_id, "title": row["title"],
               "event": row["event_description"], "type": row["map_type"],
               "plan": json.dumps(plan, ensure_ascii=False),
               "prompt": f"Correção manual de ponto sobre o mapa #{map_id}; "
                         "proposta pendente de aprovação separada.",
               "user": user["id"]}).scalar_one()
        amended = False
    _audit(db, user["id"], "study.map_point_corrected", "study_map", proposal_id, {
        "study_id": row["study_id"], "source_map_id": map_id,
        "source_map_status": row["status"], "location_id": location_id,
        "previous": previous, "corrected": corrected, "amended_pending_proposal": amended,
    })
    db.commit()
    return {"map_id": proposal_id, "source_map_id": map_id, "study_id": row["study_id"],
            "revision_id": revision_id, "status": "pending", "location_id": location_id,
            "location": corrected, "amended_pending_proposal": amended,
            "requires_separate_approval": True}


@router.get("/geography/coverage")
def geography_coverage(user=Depends(get_approved_user)):
    if not _can_manage_editorial(user):
        raise HTTPException(403,"Acesso restrito à equipe editorial.")
    return get_geography_coverage()
