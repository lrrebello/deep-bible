import hashlib
import json
import logging
import re
import threading
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.security import require_permission
from app.db.session import get_db, SessionLocal
from app.services.geography.atlas import select_historical_atlas
from app.services.ai.crypto import decrypt_secret
from app.services.ai.block_pipeline import generate_block_study
from app.api.v1.bible import BOOK_SLUGS, VERSION_SLUGS
from app.services.studies.catalog import get_demo_study
from app.services.studies.visualizations import build_visualizations

router = APIRouter(prefix="/studies", tags=["Estudos"])

class PassageText(BaseModel):
    reference: str = Field(min_length=1, max_length=500)
    text: str = Field(min_length=1, max_length=30000)
    book_id: int | None = None
    chapter_start: int | None = None
    verse_start: int | None = None
    chapter_end: int | None = None
    verse_end: int | None = None

class GenerateStudyRequest(BaseModel):
    passage_label: str = Field(min_length=1, max_length=500)
    version_code: str = Field(min_length=1, max_length=30)
    version_name: str = Field(min_length=1, max_length=180)
    passages: list[PassageText] = Field(min_length=1, max_length=20)
    theological_scope: dict = Field(default_factory=lambda: {"editorial_scope": "protestante_evangelico_amplo"})
    audience_age_group: str = Field(default="adult", pattern=r"^(child|youth|adult)$")
    audiences: list[str] = Field(default_factory=lambda: ["adult"], min_length=1, max_length=3)
    progress_token: str | None = Field(default=None, max_length=80, pattern=r"^[A-Za-z0-9_-]+$")


# Progresso da geração por etapas: registro compartilhado com a Central
# Editorial em app.services.ai.progress.
from app.services.ai.progress import (
    GenerationBusyError, generation_slot, get_progress,
    record_progress as _record_progress, start_job,
)


@router.get("/generate/progress/{token}")
def generation_progress(token: str, user=Depends(require_permission("studies.request_generation"))):
    return get_progress(token, owner=user["id"])


def _run_generation_in_background(payload, user, fn):
    """Dispara a geração principal como job e responde na hora.

    Antes a requisição ficava aberta por minutos: sair da página (ou a rede
    do celular oscilar) derrubava o fetch com "Load failed" e o resultado,
    que só existia na resposta, se perdia para o usuário — com a cota já
    gasta. Agora o job roda em thread com sessão própria, salva o estudo no
    banco independente do cliente e o acompanhamento é retomável pelo token.
    """
    def _job():
        db = SessionLocal()
        try:
            return fn(db, BackgroundTasks())
        finally:
            db.close()
    try:
        return start_job(payload.progress_token, _job, owner=user["id"],
                         owner_name=user.get("display_name") or "",
                         label=f"um estudo de {payload.passage_label}")
    except GenerationBusyError as exc:
        # Outra geração já consome a cota: recusa clara, sem gastar nada.
        raise HTTPException(status_code=409, detail=str(exc))


def _human_generation_error(exc) -> str:
    raw = str(exc or "").lower()
    if "429" in raw or "quota" in raw or "cota" in raw or "rate limit" in raw:
        return ("A cota de geração de hoje acabou antes de o estudo terminar. "
                "Nenhum estudo foi salvo nesta tentativa. Espere a cota renovar "
                "(por volta das 08:00 em Lisboa) e tente uma única vez — ficar "
                "repetindo agora só consome o pouco que resta.")
    return ("Não foi possível concluir a geração do estudo e nenhum estudo foi "
            "salvo nesta tentativa. Confira a configuração da IA em "
            "Administração antes de tentar de novo: cada nova tentativa "
            "consome cota do provedor.")


def _parse_json_response(content: str) -> dict:
    cleaned = content.strip()
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", cleaned, flags=re.IGNORECASE)
    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise RuntimeError("A IA não retornou JSON válido. Tente novamente ou escolha outro modelo.") from exc
    if not isinstance(data, dict) or not data.get("title") or not data.get("summary"):
        raise RuntimeError("A resposta da IA não contém os campos essenciais do estudo.")
    required_sections = ("interpretive_context", "exegetical_analysis", "near_context")
    missing_sections = [name for name in required_sections if not isinstance(data.get(name), dict)]
    if missing_sections:
        raise RuntimeError(
            "A IA não entregou as seções obrigatórias de contextualização e exegese: "
            + ", ".join(missing_sections)
        )
    analysis = data["exegetical_analysis"]
    if not analysis.get("central_question") or not analysis.get("main_thesis") or not analysis.get("development"):
        raise RuntimeError("A análise exegética veio incompleta; a geração será tentada em outro provedor.")
    for name in ("preceding_events", "later_developments", "character_trajectories", "narrative_echoes"):
        if not isinstance(data["near_context"].get(name), list):
            raise RuntimeError(f"A seção de contexto narrativo não contém uma lista válida em {name}.")
    return data


@router.post("/generate-set")
def generate_study_set(payload: GenerateStudyRequest, background_tasks: BackgroundTasks, user=Depends(require_permission("studies.request_generation")), db: Session=Depends(get_db), _background: bool=False):
    """Gera somente as modalidades solicitadas, cada uma como estudo independente.

    Com progress_token, vira job em segundo plano e responde na hora; o
    resultado é consultado em GET /generate/progress/{token}.
    """
    if payload.progress_token and not _background:
        return _run_generation_in_background(
            payload, user,
            lambda job_db, job_bg: generate_study_set(payload, job_bg, user, job_db, _background=True))
    if _background:  # já dentro do job que segura a trava
        return _generate_study_set_sync(payload, background_tasks, user, db)
    try:
        with generation_slot(user.get("display_name") or "",
                             f"um estudo de {payload.passage_label}"):
            return _generate_study_set_sync(payload, background_tasks, user, db)
    except GenerationBusyError as exc:
        raise HTTPException(status_code=409, detail=str(exc))


def _generate_study_set_sync(payload, background_tasks, user, db):
    results = []
    errors = []
    allowed_audiences = {"child", "youth", "adult"}
    requested_audiences = list(dict.fromkeys(payload.audiences))
    invalid_audiences = [item for item in requested_audiences if item not in allowed_audiences]
    if invalid_audiences:
        raise HTTPException(status_code=422, detail="Modalidades inválidas: " + ", ".join(invalid_audiences))
    for audience in requested_audiences:
        variant = payload.model_copy(update={"audience_age_group": audience})
        try:
            results.append(generate_study(variant, background_tasks, user, db, _background=True))
        except HTTPException as exc:
            errors.append({"audience_age_group": audience, "status_code": exc.status_code, "detail": exc.detail})
    if not results:
        raise HTTPException(status_code=502, detail={"message": "Nenhuma modalidade pôde ser gerada e nenhum estudo foi salvo. Não fique repetindo: cada tentativa consome cota.", "errors": errors})
    return {"studies": results, "errors": errors, "complete": len(results) == len(requested_audiences), "requested_audiences": requested_audiences}


@router.get("/demo")
def demo_study():
    return get_demo_study()


logger = logging.getLogger(__name__)




def _fetch_context_chapter(book: dict, chapter: int, version_code: str, db: Session | None = None) -> list[dict]:
    """Busca um capítulo de contexto na mesma fonte/tradução usada pelo leitor bíblico."""
    if version_code.upper() not in VERSION_SLUGS and db is not None:
        # Tradução moderna via API.Bible (cache renovável de 14 dias).
        try:
            from app.services.bible.api_bible import fetch_chapter as fetch_api_bible_chapter
            return fetch_api_bible_chapter(db, version_code.upper(), book["abbreviation"], chapter)["verses"]
        except Exception:
            logger.warning("Não foi possível carregar contexto da API.Bible de %s %s.", book["name"], chapter)
            return []
    version_slug = VERSION_SLUGS.get(version_code.upper())
    book_slug = BOOK_SLUGS.get(book["abbreviation"])
    if not version_slug or not book_slug:
        return []
    url = f"https://api.midvash.com/v1/{version_slug}/{book_slug}/{chapter}"
    request = Request(url, headers={"Accept": "application/json", "User-Agent": "BibliaEmProfundidade/0.4"})
    try:
        with urlopen(request, timeout=8) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (HTTPError, URLError, TimeoutError, json.JSONDecodeError):
        logger.warning("Não foi possível carregar contexto bíblico de %s %s.", book["name"], chapter)
        return []
    raw_verses = ((payload.get("data") or {}).get("verses") or [])
    result = []
    for index, item in enumerate(raw_verses, start=1):
        if isinstance(item, dict):
            number = int(item.get("verse") or item.get("number") or index)
            verse_text = str(item.get("text") or "")
        else:
            number, verse_text = index, str(item)
        if verse_text.strip():
            result.append({"number": number, "text": verse_text.strip()})
    return result


def _load_narrative_context(db: Session, payload: GenerateStudyRequest) -> list[dict]:
    """Carrega contexto anterior/posterior limitado, sem substituir o trecho escolhido."""
    selected = {}
    for passage in payload.passages:
        if passage.book_id and passage.chapter_start and passage.chapter_end:
            selected.setdefault(passage.book_id, []).append(passage)
    context, seen = [], set()
    remaining_chars = 5000
    for book_id, passages in selected.items():
        book_row = db.execute(text("""
            SELECT id,name,abbreviation,chapter_count
            FROM bible_books WHERE id=:id
        """), {"id": book_id}).mappings().first()
        if not book_row:
            continue
        book = dict(book_row)
        candidates = set()
        for passage in passages:
            start_chapter, end_chapter = passage.chapter_start, passage.chapter_end
            candidates.update(range(max(1, start_chapter - 3), start_chapter))
            candidates.add(start_chapter)
            if end_chapter != start_chapter:
                candidates.add(end_chapter)
            if end_chapter < book["chapter_count"]:
                candidates.add(end_chapter + 1)
        for chapter in sorted(candidates):
            if remaining_chars <= 0 or len(context) >= 10:
                break
            key = (book_id, chapter)
            if key in seen:
                continue
            seen.add(key)
            verses = _fetch_context_chapter(book, chapter, payload.version_code, db)
            if not verses:
                continue
            selected_ranges = [item for item in passages if item.chapter_start <= chapter <= item.chapter_end]
            if selected_ranges:
                before, after = [], []
                for verse in verses:
                    number = verse["number"]
                    is_selected = any(
                        (chapter > item.chapter_start or item.verse_start is None or number >= item.verse_start)
                        and (chapter < item.chapter_end or item.verse_end is None or number <= item.verse_end)
                        for item in selected_ranges
                    )
                    if is_selected:
                        continue
                    if any(chapter == item.chapter_start and (item.verse_start or 1) > number for item in selected_ranges):
                        before.append(verse)
                    elif any(chapter == item.chapter_end and item.verse_end is not None and number > item.verse_end for item in selected_ranges):
                        after.append(verse)
                chosen = before[-8:] + after[:8]
                position = "Versículos próximos no mesmo capítulo"
            else:
                first_selected = min(item.chapter_start for item in passages)
                if chapter < first_selected:
                    # Prioriza o trecho final do capítulo anterior, onde a narrativa
                    # costuma fazer a transição para o episódio selecionado.
                    chosen = verses[-14:]
                    position = "Contexto anterior (trecho final do capítulo)"
                else:
                    chosen = verses[:14]
                    position = "Contexto posterior (trecho inicial do capítulo)"
            excerpt = " ".join(f"{item['number']}. {item['text']}" for item in chosen)[:remaining_chars]
            if excerpt.strip():
                context.append({"reference": f"{book['name']} {chapter}", "position": position, "text": excerpt})
                remaining_chars -= len(excerpt)
    return context


def _map_image_provider_ready(db: Session) -> bool:
    config = db.execute(text("SELECT active,encrypted_api_key FROM image_provider_configs WHERE id=1")).mappings().first()
    return bool(config and config["active"] and config["encrypted_api_key"])


def _generate_map_after_study(study_id: int, user: dict):
    """Gera o mapa em segundo plano; falha visual não invalida o estudo textual."""
    from app.api.v1.editorial import MapGeneratePayload, generate_study_map
    db = SessionLocal()
    try:
        generate_study_map(study_id, MapGeneratePayload(), user, db)
    except HTTPException as exc:
        if exc.status_code != 422:
            logger.warning("Mapa automático do estudo %s não foi gerado: %s", study_id, exc.detail)
    except Exception:
        logger.exception("Falha inesperada ao gerar mapa automático do estudo %s", study_id)
    finally:
        db.close()


@router.post("/generate")
def generate_study(payload: GenerateStudyRequest, background_tasks: BackgroundTasks, user=Depends(require_permission("studies.request_generation")), db: Session = Depends(get_db), _background: bool=False):
    """Com progress_token, job em segundo plano (responde na hora e salva no
    banco independente do cliente); sem token, comportamento síncrono antigo."""
    if payload.progress_token and not _background:
        return _run_generation_in_background(
            payload, user,
            lambda job_db, job_bg: generate_study(payload, job_bg, user, job_db, _background=True))
    if _background:  # já dentro do job/conjunto que segura a trava
        return _generate_study_sync(payload, background_tasks, user, db)
    try:
        with generation_slot(user.get("display_name") or "",
                             f"um estudo de {payload.passage_label}"):
            return _generate_study_sync(payload, background_tasks, user, db)
    except GenerationBusyError as exc:
        raise HTTPException(status_code=409, detail=str(exc))


def _generate_study_sync(payload, background_tasks, user, db):
    providers = db.execute(text("SELECT * FROM ai_provider_configs WHERE is_active=TRUE ORDER BY is_primary DESC, updated_at DESC")).mappings().all()
    if not providers:
        raise HTTPException(status_code=503, detail="A inteligência artificial ainda não foi configurada pelo administrador.")
    bible_text = "\n\n".join(f"{p.reference}\n{p.text}" for p in payload.passages)
    if len(bible_text) > 50000:
        raise HTTPException(status_code=413, detail="A seleção é muito extensa para uma única solicitação. Divida o estudo em trechos menores.")
    cache_material = {
        "passage_label": payload.passage_label.strip(), "version_code": payload.version_code,
        "version_name": payload.version_name, "passages": [p.model_dump() for p in payload.passages],
        "theological_scope": payload.theological_scope, "audience_age_group": payload.audience_age_group, "prompt_version": "3.0", "methodology_version": "3.0",
    }
    cache_key = hashlib.sha256(json.dumps(cache_material, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
    db.execute(text("SELECT pg_advisory_xact_lock(hashtextextended(:key, 0))"), {"key": cache_key})
    existing = db.execute(text("""
        SELECT s.id,s.title,s.passage_label,s.status,s.created_by,sr.content,sr.version_number
        FROM shared_studies s LEFT JOIN LATERAL (
            SELECT content,version_number FROM study_revisions
            WHERE study_id=s.id AND id=CASE
              WHEN s.status='published' AND s.created_by<>:user
              THEN COALESCE(s.published_revision_id,
                            (SELECT id FROM study_revisions WHERE study_id=s.id
                             ORDER BY version_number DESC LIMIT 1))
              ELSE (SELECT id FROM study_revisions WHERE study_id=s.id
                    ORDER BY version_number DESC LIMIT 1)
            END
        ) sr ON TRUE
        WHERE s.cache_key=:key
    """), {"key": cache_key, "user": user["id"]}).mappings().first()
    if existing:
        if existing["status"] == "published" or existing["created_by"] == user["id"]:
            content = existing["content"] or {}
            content.setdefault("passage_label", existing["passage_label"])
            saved_visuals = content.get("visualizations") or {}
            saved_geography = saved_visuals.get("geography") or {}
            saved_map_plan = saved_geography.get("map_plan") if isinstance(saved_geography.get("map_plan"), dict) else {}
            if not saved_map_plan.get("event") or not saved_geography.get("points"):
                content["visualizations"] = build_visualizations(content)
            else:
                content.setdefault("visualizations", saved_visuals)
            map_plan = content.get("geography_map") if isinstance(content.get("geography_map"), dict) else {}
            saved_visuals = content.get("visualizations") if isinstance(content.get("visualizations"), dict) else {}
            saved_visual_geo = saved_visuals.get("geography") if isinstance(saved_visuals.get("geography"), dict) else {}
            saved_visual_plan = saved_visual_geo.get("map_plan") if isinstance(saved_visual_geo.get("map_plan"), dict) else {}
            map_is_relevant = bool(str(map_plan.get("event") or saved_visual_plan.get("event") or "").strip()) or bool(content.get("geography")) or bool(select_historical_atlas(existing["passage_label"], content))
            map_can_generate = existing["created_by"] == user["id"] or bool(set(user["roles"]) & {"reviewer","editor_admin","superadmin"})
            if map_is_relevant and map_can_generate:
                threading.Thread(target=_generate_map_after_study, args=(existing["id"], dict(user)), daemon=True).start()
            map_status = "queued" if map_is_relevant and map_can_generate else "not_available" if map_is_relevant else "not_needed"
            return {"study_id": existing["id"], "status": existing["status"], "reused": True, "study": content,
                    "visualizations": content["visualizations"],
                    "map_generation": {"status": map_status}}
        raise HTTPException(status_code=409, detail="Já existe uma solicitação equivalente em andamento ou aguardando revisão.")

    context_passages = _load_narrative_context(db, payload)
    provider = None
    last_error = None
    for candidate in providers:
        try:
            api_key = decrypt_secret(candidate["encrypted_api_key"])
            study_content = generate_block_study(
                candidate["base_url"], api_key, candidate["model_name"],
                payload.passage_label, payload.version_name,
                [item.model_dump() for item in payload.passages],
                context_passages, payload.audience_age_group,
                progress_callback=lambda stage, detail='': _record_progress(payload.progress_token, stage, detail),
            )
            study_content = _parse_json_response(json.dumps(study_content, ensure_ascii=False))
            provider = candidate
            break
        except Exception as exc:
            last_error = exc
            logger.warning(
                "Falha na geração do estudo com o provedor %s / modelo %s: %s",
                candidate["provider_slug"], candidate["model_name"], str(exc)[:1200],
            )
    if provider is None:
        raise HTTPException(status_code=502, detail=_human_generation_error(last_error)) from last_error

    age_labels = {"child": "Estudo infantil", "youth": "Estudo para jovens", "adult": "Estudo completo · Adultos"}
    study_content["audience_age_group"] = payload.audience_age_group
    study_content["audience_label"] = age_labels[payload.audience_age_group]
    study_content["passage_label"] = payload.passage_label
    study_content["translation"] = payload.version_name
    study_content["visualizations"] = build_visualizations(study_content)

    version_id = db.execute(text("SELECT id FROM bible_versions WHERE code=:code"), {"code": payload.version_code}).scalar()
    study_row = db.execute(text("""
        INSERT INTO shared_studies (cache_key,title,passage_label,version_id,methodology_version,prompt_version,theological_scope,status,visibility,created_by)
        VALUES (:key,:title,:passage,:version ,'3.0','3.0',CAST(:scope AS jsonb),'draft','private',:user)
        ON CONFLICT (cache_key) DO NOTHING RETURNING id
    """), {"key": cache_key, "title": str(study_content["title"])[:250], "passage": payload.passage_label,
          "version": version_id, "scope": json.dumps(payload.theological_scope, ensure_ascii=False), "user": user["id"]}).first()
    if not study_row:
        db.rollback()
        raise HTTPException(status_code=409, detail="Outro usuário concluiu uma solicitação equivalente. Atualize e consulte a biblioteca.")
    study_id = study_row[0]
    db.execute(text("""
        INSERT INTO study_revisions (study_id,version_number,content,generated_by_model,generation_metadata,created_by,change_summary)
        VALUES (:study,1,CAST(:content AS jsonb),:model,CAST(:metadata AS jsonb),:user,'Primeira geração automática; aguardando revisão editorial')
    """), {"study": study_id, "content": json.dumps(study_content, ensure_ascii=False), "model": f"{provider['display_name']} / {provider['model_name']}",
          "metadata": json.dumps({"provider": provider["provider_slug"], "model": provider["model_name"], "prompt_version": "3.0", "methodology_version": "3.0", "audience_age_group": payload.audience_age_group, "passage_count": len(payload.passages), "generation": study_content.get("generation_metadata") or {}}, ensure_ascii=False), "user": user["id"]})
    for index, passage in enumerate(payload.passages, start=1):
        if passage.book_id and passage.chapter_start and passage.chapter_end:
            db.execute(text("INSERT INTO study_passages (study_id,book_id,chapter_start,verse_start,chapter_end,verse_end,position) VALUES (:study,:book,:cs,:vs,:ce,:ve,:pos)"),
                       {"study": study_id, "book": passage.book_id, "cs": passage.chapter_start,
                        "vs": passage.verse_start or 1, "ce": passage.chapter_end,
                        "ve": passage.verse_end or 999, "pos": index})
    _record_progress(payload.progress_token, "salvar")
    db.execute(text("INSERT INTO audit_logs (actor_user_id,action,entity_type,entity_id,details) VALUES (:actor,'study.ai_generated','shared_study',:entity,jsonb_build_object('provider',CAST(:provider AS text),'model',CAST(:model AS text)))"),
               {"actor": user["id"], "entity": str(study_id), "provider": provider["provider_slug"], "model": provider["model_name"]})
    db.commit()
    map_plan = study_content.get("geography_map") if isinstance(study_content.get("geography_map"), dict) else {}
    visual_geo = (study_content.get("visualizations") or {}).get("geography") or {}
    visual_plan = visual_geo.get("map_plan") if isinstance(visual_geo.get("map_plan"), dict) else {}
    map_is_relevant = bool(map_plan.get("event") or visual_plan.get("event") or visual_geo.get("points") or study_content.get("geography")) or bool(select_historical_atlas(payload.passage_label, study_content))
    if map_is_relevant:
        threading.Thread(target=_generate_map_after_study, args=(study_id, dict(user)), daemon=True).start()
    map_status = "queued" if map_is_relevant else "not_needed"
    return {"study_id": study_id, "status": "draft", "reused": False, "study": study_content,
            "visualizations": study_content["visualizations"],
            "map_generation": {"status": map_status},
            "message": "Estudo gerado e salvo como rascunho privado. Quando houver um acontecimento geográfico relevante, o mapa será preparado em segundo plano e ficará pendente de revisão editorial. O estudo textual também precisa passar pela revisão antes da publicação."}
