import json
import hashlib
import os
import re
import time
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import FileResponse, Response
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.security import bearer_scheme, get_approved_user, get_current_user, require_permission
from app.db.session import get_db
from app.schemas.library import NoteRequest, ReviewRequest, StudyDraftRequest, StudyIdentityRequest, SuggestionRequest
from app.services.studies.kids_pdf import (
    build_kids_story_pdf, kids_story_filename, normalize_audience, plan_kids_story,
)
from app.services.studies.share_image import build_share_image, share_image_filename
from app.services.studies.thumbnails import CACHE_HEADERS, thumbnail_path
from app.services.studies.ecclesia_package import build_ecclesia_package
from app.api.v1.bible import (
    _api_bible_configured, _default_version_code, _version_is_available,
    fetch_chapter_text,
)
from app.services.bible.passage import (
    is_short_passage, match_version, normalize_text, parse_passage_label,
    plan_chapters, structured_passage,
)
from app.services.bible.passage_backfill import derive_study_passage
from app.services.studies.visualizations import build_visualizations
from app.services.studies.public_access import (
    can_read_full_study, child_reader_content, is_child_content,
    public_study_content,
)
from app.services.studies.previous_context import with_previous_story_context

router = APIRouter(prefix="/library", tags=["Biblioteca compartilhada"])


def _optional_reader_user(credentials, db):
    """Quem pode ler o estudo completo, se houver sessão válida.

    Visitante, sessão inválida/expirada e cadastro recusado viram None
    (vitrine pública); conta pendente ou aprovada lê tudo.
    """
    if credentials is None:
        return None
    try:
        user = get_current_user(credentials, db)
    except HTTPException:
        return None
    return user if can_read_full_study(user) else None


def _require_reader_user(credentials, db):
    user = _optional_reader_user(credentials, db)
    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Entre ou crie sua conta gratuita para ver o estudo "
                   "completo e baixar os arquivos.",
            headers={"WWW-Authenticate": "Bearer"})
    return user

# Público/faixa etária do estudo: mora no conteúdo da revisão
# (audience_age_group, gravado na geração e normalizado na importação).
# Estudos antigos sem o campo contam como adultos, que era o único formato.
# A expressão espera a revisão na alias `sr`, como nas consultas abaixo.
_AUDIENCE_SQL = """
    CASE lower(COALESCE(NULLIF(sr.content->>'audience_age_group', ''),
                        NULLIF(sr.content#>>'{generation_metadata,audience_age_group}', ''),
                        'adult'))
        WHEN 'child' THEN 'child' WHEN 'crianca' THEN 'child'
        WHEN 'criança' THEN 'child' WHEN 'infantil' THEN 'child'
        WHEN 'youth' THEN 'youth' WHEN 'jovem' THEN 'youth' WHEN 'jovens' THEN 'youth'
        ELSE 'adult'
    END
"""


def _study_cache_key(identity: StudyIdentityRequest) -> str:
    canonical = {
        "version_code": identity.version_code,
        "methodology_version": identity.methodology_version,
        "prompt_version": identity.prompt_version,
        "theological_scope": identity.theological_scope,
        "passages": [item.model_dump() for item in identity.passages],
    }
    serialized = json.dumps(canonical, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


def _audit(db: Session, actor_id: int, action: str, entity_type: str, entity_id: int, details: dict | None = None):
    db.execute(text("""
        INSERT INTO audit_logs (actor_user_id, action, entity_type, entity_id, details)
        VALUES (:actor, :action, :entity_type, :entity_id, CAST(:details AS jsonb))
    """), {"actor": actor_id, "action": action, "entity_type": entity_type, "entity_id": str(entity_id), "details": json.dumps(details or {})})


# Ordenações da biblioteca. O padrão é a ordem bíblica: quem segue uma
# trilha (Gênesis 1, 2, 3, 4…) encontra os estudos em sequência, com as
# faixas da mesma passagem adjacentes (adulto, jovem, criança).
#
# A passagem que ordena vem de study_passages quando existe. Estudo
# legado importado antes da passagem estruturada só tem o rótulo em
# texto ("Gênesis 2"): sem derivar do rótulo, ele caía no fim da ordem
# bíblica (NULLS LAST), depois de João. Por isso a lista resolve a
# passagem em Python com o mesmo parser do texto base e só depois
# filtra, ordena e pagina — divisória por livro e filtro por
# livro/testamento usam a mesma fonte resolvida. O backfill em
# apply_migrations grava a linha que falta; este fallback cobre o que
# ele não alcançar, sem inventar passagem.
_AUDIENCE_ORDER = {"adult": 0, "youth": 1, "child": 2}


def _resolve_library_passage(row: dict, books: list[dict], books_by_id: dict):
    """Preenche book_name/books e a chave de ordem bíblica da linha."""
    book_ids = list(row.pop("_book_ids") or [])
    testaments = list(row.pop("_testaments") or [])
    if row.get("_canonical_order") is None:
        content = {
            "passage_label": row.pop("_content_passage_label", None),
            "generation_metadata": row.pop("_generation_metadata", None) or {},
        }
        passage = derive_study_passage(content, row.get("passage_label"), books)
        if passage and passage.get("book_id") in books_by_id:
            book = books_by_id[passage["book_id"]]
            row["_canonical_order"] = book["canonical_order"]
            row["_chapter_start"] = passage["chapter_start"]
            row["_verse_start"] = passage.get("verse_start") or 1
            row["_chapter_end"] = passage["chapter_end"]
            row["_verse_end"] = passage.get("verse_end")
            row["book_name"] = book["name"]
            if book["id"] not in book_ids:
                book_ids.append(book["id"])
            if book["testament"] not in testaments:
                testaments.append(book["testament"])
    else:
        row.pop("_content_passage_label", None)
        row.pop("_generation_metadata", None)
    row["books"] = list(row.get("books") or [])
    if row.get("book_name") and row["book_name"] not in row["books"]:
        row["books"].append(row["book_name"])
    row["_book_ids"] = book_ids
    row["_testaments"] = testaments
    return row


def _library_sort_key(row: dict, sort: str):
    published = row.get("published_at")
    stamp = published.timestamp() if published else None
    if sort == "recent":
        return (stamp is None, -(stamp or 0), -row["id"])
    if sort == "oldest":
        return (stamp is None, stamp or 0, row["id"])
    if sort == "title":
        return ((row.get("title") or "").lower(), row["id"])
    return (
        row.get("_canonical_order") or 999,
        row.get("_chapter_start") or 999,
        row.get("_verse_start") or 999,
        row.get("_chapter_end") or 999,
        _AUDIENCE_ORDER.get(row.get("audience_age_group"), 0),
        stamp is None, -(stamp or 0), -row["id"],
    )


def _parse_search_passage(q: str | None, books: list[dict]) -> dict | None:
    """Busca que é uma referência ("Gênesis 1", "João 21,15-17") vira
    passagem estruturada; texto livre devolve None e cai na busca textual.
    "João 3.16" também é referência: ponto entre números vira vírgula."""
    if not q or not q.strip():
        return None
    return parse_passage_label(re.sub(r"(\d)\.(\d)", r"\1,\2", q.strip()), books)


def _passage_overlaps(row: dict, query: dict) -> bool:
    """A passagem do estudo cobre a referência buscada, no mesmo livro.

    Capítulo exato: "Gênesis 1" casa com o estudo de Gênesis 1 (e com um
    panorâmico que o inclua), nunca com Gênesis 10–13 nem com outro livro
    que só mencione o texto no resumo — a busca por trecho de texto
    pegava todos esses (2026-12-28).
    """
    if query["book_id"] not in (row.get("_book_ids") or []):
        return False
    chapter_start, chapter_end = row.get("_chapter_start"), row.get("_chapter_end")
    if not chapter_start or not chapter_end:
        return False
    verse_end = row.get("_verse_end")
    row_start = (chapter_start, row.get("_verse_start") or 1)
    # verse_end 999 é a convenção de capítulo inteiro da geração.
    row_end = (chapter_end, verse_end if verse_end and verse_end < 999 else 999)
    query_start = (query["chapter_start"], query.get("verse_start") or 1)
    query_end = (query["chapter_end"], query.get("verse_end") or 999)
    return row_start <= query_end and query_start <= row_end


def _library_search_matches(row: dict, needle: str, passage_query: dict | None) -> bool:
    if passage_query is not None:
        return _passage_overlaps(row, passage_query)
    haystack = normalize_text(" ".join(str(row.get(field) or "") for field in (
        "title", "passage_label", "subtitle", "_summary_full",
        "_topics_text", "book_name")) + " " + " ".join(row.get("books") or []))
    return needle in haystack


@router.get("/studies")
def list_published_studies(
    q: str | None = Query(default=None, max_length=120),
    book_id: int | None = Query(default=None, ge=1),
    testament: str | None = Query(default=None, pattern="^(AT|NT)$"),
    audience: str | None = Query(default=None, pattern="^(adult|youth|child)$"),
    sort: str = Query(default="bible", pattern="^(bible|recent|oldest|title)$"),
    limit: int = Query(default=30, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    """Galeria pública: somente estudos publicados e compartilhados (não exige login).

    Devolve um resumo leve de cada estudo; o conteúdo completo vem de /studies/{id}.
    A busca cobre título, passagem, livro, subtítulo, resumo e temas;
    referência com capítulo ("Gênesis 1") casa pela passagem exata. A
    ordenação padrão é a ordem bíblica da primeira passagem do estudo,
    derivada do rótulo quando o estudo legado não tem passagem gravada.
    """
    books = [dict(r) for r in db.execute(text(
        "SELECT id, name, abbreviation, testament, canonical_order, chapter_count "
        "FROM bible_books ORDER BY canonical_order")).mappings().all()]
    books_by_id = {book["id"]: book for book in books}
    rows = db.execute(text(f"""
        SELECT s.id, s.title, s.passage_label, s.published_at, s.updated_at,
               sr.version_number,
               sr.content->>'subtitle' AS subtitle,
               sr.content->>'summary' AS _summary_full,
               sr.content->>'passage_label' AS _content_passage_label,
               sr.content->'generation_metadata' AS _generation_metadata,
               (sr.content->'theological_topics')::text AS _topics_text,
               COALESCE(sr.content->>'translation', v.name) AS translation,
               ({_AUDIENCE_SQL}) AS audience_age_group,
               fp.book_name,
               fp.canonical_order AS _canonical_order,
               fp.chapter_start AS _chapter_start,
               fp.verse_start AS _verse_start,
               fp.chapter_end AS _chapter_end,
               fp.verse_end AS _verse_end,
               (SELECT COALESCE(array_agg(DISTINCT b.name), '{{}}') FROM study_passages sp
                  JOIN bible_books b ON b.id=sp.book_id WHERE sp.study_id=s.id) AS books,
               (SELECT COALESCE(array_agg(DISTINCT sp.book_id), '{{}}') FROM study_passages sp
                  WHERE sp.study_id=s.id) AS _book_ids,
               (SELECT COALESCE(array_agg(DISTINCT b.testament), '{{}}') FROM study_passages sp
                  JOIN bible_books b ON b.id=sp.book_id WHERE sp.study_id=s.id) AS _testaments
        FROM shared_studies s
        LEFT JOIN bible_versions v ON v.id=s.version_id
        LEFT JOIN LATERAL (
            SELECT version_number, content FROM study_revisions
            WHERE study_id=s.id
              AND id=COALESCE(s.published_revision_id,
                              (SELECT id FROM study_revisions WHERE study_id=s.id
                               ORDER BY version_number DESC LIMIT 1))
        ) sr ON TRUE
        LEFT JOIN LATERAL (
            SELECT b.name AS book_name, b.canonical_order,
                   sp.chapter_start, sp.verse_start, sp.chapter_end, sp.verse_end
            FROM study_passages sp JOIN bible_books b ON b.id=sp.book_id
            WHERE sp.study_id=s.id
            ORDER BY sp.position ASC, b.canonical_order ASC, sp.chapter_start ASC
            LIMIT 1
        ) fp ON TRUE
        WHERE s.status='published' AND s.visibility='shared'
          AND s.deleted_at IS NULL
          AND (CAST(:audience AS text) IS NULL OR ({_AUDIENCE_SQL}) = CAST(:audience AS text))
    """), {"audience": audience}).mappings().all()

    items = [_resolve_library_passage(dict(row), books, books_by_id) for row in rows]
    needle = normalize_text(q) if q and q.strip() else ""
    if needle:
        # Referência com capítulo casa pela passagem, não por trecho de
        # texto: "Gênesis 1" não pode trazer Gênesis 10–13.
        passage_query = _parse_search_passage(q, books)
        items = [row for row in items
                 if _library_search_matches(row, needle, passage_query)]
    if book_id is not None:
        items = [row for row in items if book_id in row["_book_ids"]]
    if testament is not None:
        items = [row for row in items if testament in row["_testaments"]]
    items.sort(key=lambda row: _library_sort_key(row, sort))

    page = []
    for row in items[offset:offset + limit]:
        row["summary"] = (row.pop("_summary_full") or "")[:400] or None
        page.append({key: value for key, value in row.items()
                     if not key.startswith("_")})
    return page



@router.get("/my-studies")
def list_my_studies(limit: int = Query(default=50, ge=1, le=100), offset: int = Query(default=0, ge=0),
                    user=Depends(get_approved_user), db: Session = Depends(get_db)):
    """Estudos criados pelo usuário logado, em qualquer estado (rascunho, em revisão, publicado...)."""
    rows = db.execute(text(f"""
        SELECT s.id, s.title, s.passage_label, s.status, s.visibility, s.created_at, s.updated_at, s.published_at,
               sr.version_number, sr.content->>'subtitle' AS subtitle, left(sr.content->>'summary', 400) AS summary,
               COALESCE(sr.content->>'translation', v.name) AS translation,
               ({_AUDIENCE_SQL}) AS audience_age_group
        FROM shared_studies s
        LEFT JOIN bible_versions v ON v.id=s.version_id
        LEFT JOIN LATERAL (
            SELECT version_number, content FROM study_revisions
            WHERE study_id=s.id ORDER BY version_number DESC LIMIT 1
        ) sr ON TRUE
        WHERE s.created_by=:user AND s.deleted_at IS NULL
        ORDER BY s.updated_at DESC, s.id DESC
        LIMIT :limit OFFSET :offset
    """), {"user": user["id"], "limit": limit, "offset": offset}).mappings().all()
    return [dict(row) for row in rows]


@router.delete("/my-studies/{study_id}")
def delete_my_study(study_id: int, user=Depends(get_approved_user), db: Session=Depends(get_db)):
    """O autor pode excluir seus próprios rascunhos; a equipe com studies.manage pode excluir qualquer estudo."""
    row=db.execute(text("""
      SELECT id,created_by,status,visibility,deleted_at FROM shared_studies WHERE id=:id FOR UPDATE
    """),{"id":study_id}).mappings().first()
    if not row or row["deleted_at"] is not None:
        raise HTTPException(status_code=404,detail="Estudo não encontrado ou já excluído.")
    can_manage=db.execute(text("""
      SELECT EXISTS(
        SELECT 1 FROM user_roles ur JOIN role_permissions rp ON rp.role_id=ur.role_id
        JOIN permissions p ON p.id=rp.permission_id
        WHERE ur.user_id=:user AND p.slug='studies.manage'
      )
    """),{"user":user["id"]}).scalar_one()
    is_owner=row["created_by"]==user["id"]
    if not can_manage and not (is_owner and row["status"] in ("draft","changes_requested")):
        raise HTTPException(status_code=403,detail="Você só pode excluir seus próprios rascunhos ou estudos com correções solicitadas.")
    replacement_key=hashlib.sha256(f"deleted-study:{study_id}:{user['id']}:{time.time_ns()}".encode()).hexdigest()
    db.execute(text("""
      UPDATE shared_studies SET deleted_previous_status=status,
        deleted_previous_visibility=visibility,status='archived',visibility='private',
        deleted_at=NOW(),deleted_by=:user,cache_key=:cache_key,updated_at=NOW()
      WHERE id=:id
    """),{"id":study_id,"user":user["id"],"cache_key":replacement_key})
    _audit(db,user["id"],"study.deleted","shared_study",study_id,
           {"previous_status":row["status"],"previous_visibility":row["visibility"]})
    db.commit()
    return {"study_id":study_id,"deleted":True,"recoverable":True}


@router.get("/my-studies/{study_id}")
def get_my_study(study_id: int, user=Depends(get_approved_user), db: Session = Depends(get_db)):
    """Abre um estudo do próprio usuário (inclusive rascunhos privados). Nunca expõe estudos de terceiros."""
    row = db.execute(text("""
        SELECT s.id, s.title, s.passage_label, s.status, s.visibility, s.published_at,
               sr.version_number, sr.content, sr.generated_by_model, sr.generation_metadata
        FROM shared_studies s
        JOIN LATERAL (
            SELECT version_number, content, generated_by_model, generation_metadata
            FROM study_revisions WHERE study_id=s.id ORDER BY version_number DESC LIMIT 1
        ) sr ON TRUE
        WHERE s.id=:id AND s.created_by=:user AND s.deleted_at IS NULL
    """), {"id": study_id, "user": user["id"]}).mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="Estudo não encontrado.")
    result = dict(row)
    content = dict(result.get("content") or {})
    content.setdefault("passage_label", result.get("passage_label"))
    current_visuals = content.get("visualizations") or {}
    current_geography = current_visuals.get("geography") or {}
    if not current_geography.get("map_plan"):
        content["visualizations"] = build_visualizations(content)
    result["content"] = with_previous_story_context(content)
    return result


@router.get("/my-studies/{study_id}/maps")
def get_my_study_maps(study_id: int, user=Depends(get_approved_user), db: Session = Depends(get_db)):
    """Mapa aprovado na tela do estudo ainda não publicado (dono ou equipe editorial).

    A tela do estudo só buscava o endpoint público, que exige estudo publicado:
    na prévia da Central Editorial e no estudo do autor o mapa aprovado nunca
    aparecia. Aqui vale o mapa aprovado mais recente, de qualquer revisão —
    quem pode abrir o estudo na manutenção pode vê-lo na tela do estudo.
    """
    row = db.execute(text(
        "SELECT created_by FROM shared_studies WHERE id=:id AND deleted_at IS NULL"),
        {"id": study_id}).mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="Estudo não encontrado.")
    if row["created_by"] != user["id"] and not set(user["roles"]) & {"reviewer", "editor_admin", "superadmin"}:
        raise HTTPException(status_code=403, detail="Acesso não autorizado.")
    rows = db.execute(text("""
        SELECT id,title,event_description,map_type,map_plan,model_name,storage_filename,reviewed_at
        FROM study_maps
        WHERE study_id=:id AND status='approved'
        ORDER BY reviewed_at DESC NULLS LAST,id DESC LIMIT 1
    """), {"id": study_id}).mappings().all()
    # Sem public_url: o arquivo público só existe para estudo publicado e o
    # mapa vetorial nem arquivo tem (a tela renderiza o map_plan).
    return [{**dict(row), "public_url": None} for row in rows]


@router.get("/studies/{study_id}")
def get_published_study(
        study_id: int, response: Response,
        credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
        db: Session = Depends(get_db)):
    """Estudo publicado: vitrine para visitante, completo para logado.

    Sem conta, a resposta traz só infográfico e abas (allowlist em
    public_access); o estudo completo nem sai do servidor. Logado —
    inclusive conta nova aguardando aprovação — recebe tudo.
    """
    row = db.execute(text("""
        SELECT s.id, s.title, s.passage_label, s.status, s.published_at,
               sr.version_number, sr.content, sr.generated_by_model, sr.generation_metadata
        FROM shared_studies s
        JOIN LATERAL (
            SELECT version_number, content, generated_by_model, generation_metadata
            FROM study_revisions WHERE study_id=s.id
              AND id=COALESCE(s.published_revision_id,
                              (SELECT id FROM study_revisions WHERE study_id=s.id
                               ORDER BY version_number DESC LIMIT 1))
        ) sr ON TRUE
        WHERE s.id=:id AND s.status='published' AND s.visibility='shared'
    """), {"id": study_id}).mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="Estudo publicado não encontrado.")
    result = dict(row)
    content = dict(result.get("content") or {})
    content.setdefault("passage_label", result.get("passage_label"))
    current_visuals = content.get("visualizations") or {}
    current_geography = current_visuals.get("geography") or {}
    if "historical_atlas" not in current_geography:
        content["visualizations"] = build_visualizations(content)
    # A resposta muda com o login: nenhum cache compartilhado pode
    # guardar a vitrine para o logado nem o completo para o visitante.
    response.headers["Vary"] = "Authorization"
    if _optional_reader_user(credentials, db) is not None:
        response.headers["Cache-Control"] = "private, no-store"
        # Infantil enxuto: logar libera passagem/PDF/jogos, não entrega
        # línguas/tradições/autores guardados de estudos antigos.
        result["content"] = (
            child_reader_content(content) if is_child_content(content)
            else with_previous_story_context(content))
        result["access_level"] = "full"
        result["full_study_locked"] = False
    else:
        response.headers["Cache-Control"] = "public, max-age=60"
        result["content"] = public_study_content(content)
        # Bastidor de geração também não é vitrine.
        result.pop("generated_by_model", None)
        result.pop("generation_metadata", None)
        result["access_level"] = "public"
        result["full_study_locked"] = True
    return result



# --- Texto base do estudo ("Ler a passagem") -------------------------------
# O texto vem da fonte ao exibir (API.Bible com cache/atribuição, ou base
# local de domínio público) e nunca é copiado para dentro do estudo.
# Estudo gerado aqui tem passagem estruturada; importado por JSON pode só
# ter o rótulo em texto, que o parser lê. Sem passagem única identificável
# o bloco não aparece; tradução/API indisponível vira aviso humano curto
# e o estudo continua normal.

def _study_passage(db: Session, study_id: int, passage_label, content: dict):
    rows = db.execute(text("""
        SELECT sp.book_id, sp.chapter_start, sp.verse_start,
               sp.chapter_end, sp.verse_end,
               b.name AS book_name, b.abbreviation AS book_abbreviation,
               b.chapter_count
        FROM study_passages sp JOIN bible_books b ON b.id=sp.book_id
        WHERE sp.study_id=:id ORDER BY sp.position
    """), {"id": study_id}).mappings().all()
    if rows:
        row = dict(rows[0])
        # verse_end 999 é a convenção de capítulo inteiro da geração.
        if row["verse_end"] and row["verse_end"] >= 999:
            row["verse_end"] = None
        if row["verse_start"] == 1 and row["verse_end"] is None:
            row["verse_start"] = None
        return row
    books = [dict(r) for r in db.execute(text(
        "SELECT id, name, abbreviation, chapter_count FROM bible_books"
    )).mappings().all()]
    return structured_passage(content, books) \
        or parse_passage_label(passage_label, books)


def _passage_text(db: Session, study: dict, requested_chapter=None) -> dict:
    content = study.get("content") or {}
    passage = _study_passage(db, study["id"], study.get("passage_label"), content)
    if not passage:
        return {"available": False, "reason": "no_passage",
                "message": "Este estudo não tem uma passagem única para mostrar."}
    versions = [dict(r) for r in db.execute(text("""
        SELECT id, code, name, can_display_full_text, source_provider, attribution
        FROM bible_versions WHERE is_active=TRUE ORDER BY id
    """)).mappings().all()]
    metadata = content.get("generation_metadata") \
        if isinstance(content.get("generation_metadata"), dict) else {}
    version = None
    if study.get("version_id"):
        version = next((v for v in versions if v["id"] == study["version_id"]), None)
    if version is None:
        version = match_version(versions, [
            metadata.get("version_code"), content.get("translation"),
            metadata.get("version_name")])
    if version is None:
        # Estudo sem tradução registrada: vale a principal do sistema.
        code = _default_version_code(versions, _api_bible_configured(db))
        version = next((v for v in versions if v["code"] == code), None)
    base = {"passage_label": study.get("passage_label"),
            "version": version["code"] if version else None,
            "version_name": version["name"] if version else None,
            "short": is_short_passage(passage)}
    if version is None or not _version_is_available(version, _api_bible_configured(db)):
        return {**base, "available": False, "reason": "version_unavailable",
                "message": "O texto nesta tradução não está disponível agora. "
                           "Você pode ler a passagem na sua Bíblia enquanto isso."}
    plan = plan_chapters(passage, requested_chapter)
    if plan["mode"] == "invalid":
        return {**base, "available": False, "reason": "invalid_chapter",
                "message": "Esse capítulo não faz parte da passagem do estudo."}
    if plan["mode"] == "long":
        # Livro inteiro não vira parede de texto: um capítulo por vez.
        return {**base, "available": True, "mode": "long", "chapters": [],
                "available_chapters": plan["available_chapters"],
                "book_name": passage["book_name"], "verse_count": None,
                "copyright": version.get("attribution")}
    book = {"id": passage["book_id"], "name": passage["book_name"],
            "abbreviation": passage["book_abbreviation"],
            "chapter_count": passage.get("chapter_count")}
    chapters = []
    copyright_text = None
    source = None
    try:
        for entry in plan["chapters"]:
            result = fetch_chapter_text(
                db, book, entry["chapter"], version["code"],
                entry["verse_start"], entry["verse_end"])
            chapters.append({"book": passage["book_name"],
                             "chapter": entry["chapter"],
                             "verses": result["verses"]})
            copyright_text = copyright_text or result.get("copyright")
            source = source or result.get("source")
    except HTTPException as exc:
        return {**base, "available": False, "reason": "source_unavailable",
                "message": str(exc.detail)}
    return {**base, "available": True, "mode": plan["mode"],
            "chapters": chapters,
            "available_chapters": plan["available_chapters"],
            "book_name": passage["book_name"],
            "verse_count": sum(len(c["verses"]) for c in chapters),
            "copyright": copyright_text or version.get("attribution"),
            "source": source}


def _passage_study_row(db: Session, study_id: int, published_only: bool):
    where = "AND s.status='published' AND s.visibility='shared'" if published_only else ""
    return db.execute(text(f"""
        SELECT s.id, s.passage_label, s.version_id, s.created_by, sr.content
        FROM shared_studies s
        JOIN LATERAL (
            SELECT content FROM study_revisions WHERE study_id=s.id
              AND id=COALESCE(s.published_revision_id,
                              (SELECT id FROM study_revisions WHERE study_id=s.id
                               ORDER BY version_number DESC LIMIT 1))
        ) sr ON TRUE
        WHERE s.id=:id AND s.deleted_at IS NULL {where}
    """), {"id": study_id}).mappings().first()


@router.get("/studies/{study_id}/passage-text")
def get_published_study_passage_text(
        study_id: int, chapter: int | None = Query(default=None, ge=1),
        credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
        db: Session = Depends(get_db)):
    # Ler a passagem dentro do estudo é aprofundamento: só logado.
    _require_reader_user(credentials, db)
    row = _passage_study_row(db, study_id, published_only=True)
    if not row:
        raise HTTPException(status_code=404, detail="Estudo publicado não encontrado.")
    return _passage_text(db, dict(row), chapter)


@router.get("/my-studies/{study_id}/passage-text")
def get_my_study_passage_text(
        study_id: int, chapter: int | None = Query(default=None, ge=1),
        user=Depends(get_approved_user), db: Session = Depends(get_db)):
    row = _passage_study_row(db, study_id, published_only=False)
    if not row:
        raise HTTPException(status_code=404, detail="Estudo não encontrado.")
    if row["created_by"] != user["id"] and not set(user["roles"]) & {
            "reviewer", "editor_admin", "superadmin"}:
        raise HTTPException(status_code=403, detail="Acesso não autorizado.")
    return _passage_text(db, dict(row), chapter)


def _approved_image_paths(db: Session, study_id: int) -> dict:
    """Imagem aprovada mais recente por cena (scene_index -> caminho)."""
    rows = db.execute(text("""
        SELECT DISTINCT ON (scene_index) scene_index, storage_filename
        FROM study_images WHERE study_id=:id AND status='approved'
        ORDER BY scene_index, reviewed_at DESC NULLS LAST, id DESC
    """), {"id": study_id}).mappings().all()
    root = Path(__file__).resolve().parents[3] / "storage" / "study-images"
    paths = {}
    for row in rows:
        filename = row["storage_filename"]
        if Path(filename).name != filename:
            continue
        path = root / filename
        if path.is_file():
            paths[row["scene_index"]] = path
    return paths


@router.get("/studies/{study_id}/share-image.png")
def get_study_share_image(study_id: int, formato: str = Query(default="poster",
                                                              pattern="^(poster|og)$"),
                          credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
                          db: Session = Depends(get_db)):
    """Pôster do infográfico para compartilhar (WhatsApp/redes) e cartão
    Open Graph (`?formato=og`, 1200x630) do link no Facebook.

    Só estudo publicado e compartilhado: rascunho e estudo pessoal não
    compartilham, para não vazar o que ainda está em revisão. O cartão
    OG é público (é a vitrine do link nas redes); baixar o pôster é
    download, e download é só para logado.
    """
    if formato != "og":
        _require_reader_user(credentials, db)
    row = db.execute(text("""
        SELECT s.id, s.title, s.passage_label, sr.content
        FROM shared_studies s
        JOIN LATERAL (
            SELECT content FROM study_revisions WHERE study_id=s.id
              AND id=COALESCE(s.published_revision_id,
                              (SELECT id FROM study_revisions WHERE study_id=s.id
                               ORDER BY version_number DESC LIMIT 1))
        ) sr ON TRUE
        WHERE s.id=:id AND s.status='published' AND s.visibility='shared'
    """), {"id": study_id}).mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="Estudo publicado não encontrado.")
    content = dict(row["content"] or {})
    content.setdefault("title", row["title"])
    content.setdefault("passage_label", row["passage_label"])
    public_url = (os.environ.get("BEREIA_PUBLIC_URL")
                  or "https://bereia.hopto.org").rstrip("/")
    site_label = f"{public_url.split('://', 1)[-1]}/estudo/{study_id}"
    png = build_share_image(content, row["passage_label"],
                            _approved_image_paths(db, study_id),
                            site_label=site_label, og=formato == "og")
    return Response(
        content=png,
        media_type="image/png",
        headers={
            "Content-Disposition":
                f'inline; filename="{share_image_filename(content["title"], row["passage_label"])}"',
            "Cache-Control": ("public, max-age=3600" if formato == "og"
                              else "private, max-age=3600"),
        },
    )


@router.get("/studies/{study_id}/historia-infantil.pdf")
def download_child_story_pdf(
        study_id: int,
        credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
        db: Session = Depends(get_db)):
    """História ilustrada em PDF para o leitor do estudo infantil.

    Diferente da exportação Kids administrativa (`kids-story.pdf`, que
    alimenta o Ecclesia), esta é a leitura da família no próprio
    Bereia: estudo infantil publicado, conteúdo da vitrine e imagens
    aprovadas. Download segue a vitrine — só para quem tem conta
    (pendente ou aprovada); visitante joga sem login, mas não baixa.
    """
    _require_reader_user(credentials, db)
    row = db.execute(text("""
        SELECT s.id, s.title, s.passage_label, sr.content
        FROM shared_studies s
        JOIN LATERAL (
            SELECT content FROM study_revisions WHERE study_id=s.id
              AND id=COALESCE(s.published_revision_id,
                              (SELECT id FROM study_revisions WHERE study_id=s.id
                               ORDER BY version_number DESC LIMIT 1))
        ) sr ON TRUE
        WHERE s.id=:id AND s.status='published' AND s.visibility='shared'
    """), {"id": study_id}).mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="Estudo publicado não encontrado.")
    content = dict(row["content"] or {})
    content.setdefault("title", row["title"])
    content.setdefault("passage_label", row["passage_label"])
    if normalize_audience(content) != "child":
        raise HTTPException(
            status_code=422,
            detail="A história ilustrada em PDF é do estudo para crianças.")
    # Só o conteúdo da vitrine entra no PDF do leitor.
    public = public_study_content(content)
    public.setdefault("title", row["title"])
    public.setdefault("passage_label", row["passage_label"])
    try:
        pdf_bytes, story = build_kids_story_pdf(
            public, row["passage_label"], _approved_image_paths(db, study_id))
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    filename = kids_story_filename(story.title, story.passage_label)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "Cache-Control": "private, no-store",
        },
    )


@router.get("/studies/{study_id}/images")
def get_published_study_images(study_id: int, db: Session = Depends(get_db)):
    """Imagens APROVADAS de um estudo publicado (público). Imagens pendentes ou rejeitadas nunca aparecem aqui."""
    published = db.execute(text("SELECT 1 FROM shared_studies WHERE id=:id AND status='published' AND visibility='shared'"),
                           {"id": study_id}).scalar()
    if not published:
        raise HTTPException(status_code=404, detail="Estudo publicado não encontrado.")
    rows = db.execute(text("""
        SELECT DISTINCT ON (scene_index) id, scene_index, title, storage_filename
        FROM study_images WHERE study_id=:id AND status='approved'
        ORDER BY scene_index, reviewed_at DESC NULLS LAST, id DESC
    """), {"id": study_id}).mappings().all()
    result = []
    for row in rows:
        item = dict(row)
        item["public_url"] = f"/api/v1/library/images/{item['storage_filename']}"
        result.append(item)
    return result


def _optional_approved_user(credentials, db):
    """Usuário aprovado se houver sessão válida; visitante vira None.

    Sessão válida vira usuário; visitante vira None. Quem exporta é
    só a equipe administrativa (editor_admin/superadmin).
    """
    if credentials is None:
        return None
    try:
        user = get_current_user(credentials, db)
    except HTTPException:
        return None
    return user if user.get("approval_status") == "approved" else None


def _kids_story_context(study_id: int, working: bool, credentials, db: Session):
    user = _optional_approved_user(credentials, db)
    row = db.execute(text("""
        SELECT s.id, s.title, s.passage_label, s.status, s.visibility, s.created_by,
               s.published_revision_id
        FROM shared_studies s
        WHERE s.id=:id AND s.deleted_at IS NULL
    """), {"id": study_id}).mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="Estudo não encontrado.")
    published = row["status"] == "published" and row["visibility"] == "shared"
    can_manage = bool(user and (row["created_by"] == user["id"]
                                or set(user["roles"]) & {"reviewer", "editor_admin", "superadmin"}))
    if not published and not can_manage:
        # Não confirma a existência de rascunho para quem não pode vê-lo.
        raise HTTPException(status_code=404, detail="Estudo não encontrado.")
    # Exportar é administrativo (decisão do Lucas, 2026-12-27): leitor,
    # colaborador, revisor e visitante não exportam, nem de publicado.
    if not (user and set(user["roles"]) & {"editor_admin", "superadmin"}):
        raise HTTPException(
            status_code=403,
            detail="A exportação é administrativa e fica com a equipe editorial.")
    # Manutenção exporta a revisão de trabalho; leitura pública, a publicada.
    use_working = working and can_manage
    revision = db.execute(text("""
        SELECT id, version_number, content FROM study_revisions
        WHERE study_id=:id AND id=COALESCE(
            CASE WHEN :working THEN NULL ELSE :published_revision END,
            (SELECT id FROM study_revisions WHERE study_id=:id
             ORDER BY version_number DESC LIMIT 1))
    """), {"id": study_id, "working": use_working,
           "published_revision": row["published_revision_id"]}).mappings().first()
    if not revision:
        raise HTTPException(status_code=404, detail="Estudo sem revisão para exportar.")
    content = dict(revision["content"] or {})
    content.setdefault("title", row["title"])
    content.setdefault("passage_label", row["passage_label"])
    if normalize_audience(content) != "child":
        raise HTTPException(
            status_code=422,
            detail="A história Kids só é exportada de estudo para crianças. "
                   "Este estudo é de outro público; gere ou importe a versão infantil dele.")
    image_rows = db.execute(text("""
        SELECT DISTINCT ON (scene_index) scene_index, storage_filename
        FROM study_images WHERE study_id=:id AND status='approved'
        ORDER BY scene_index, reviewed_at DESC NULLS LAST, id DESC
    """), {"id": study_id}).mappings().all()
    root = Path(__file__).resolve().parents[3] / "storage" / "study-images"
    approved_images = {}
    for image in image_rows:
        filename = image["storage_filename"]
        if Path(filename).name != filename:
            continue
        path = root / filename
        if path.is_file():
            approved_images[image["scene_index"]] = path
    return row, content, approved_images, user


@router.get("/studies/{study_id}/kids-story")
def kids_story_readiness(
    study_id: int,
    working: bool = Query(default=False),
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
):
    """O que falta para a história Kids sair completa (aviso antes de exportar)."""
    row, content, approved_images, _user = _kids_story_context(study_id, working, credentials, db)
    try:
        story = plan_kids_story(content, row["passage_label"], set(approved_images))
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {
        "study_id": study_id,
        "audience_age_group": "child",
        "can_export": True,
        "cover_missing": story.cover_missing,
        "missing_scenes": story.missing_scenes,
        "stages": len(story.stages),
        "filename": kids_story_filename(story.title, story.passage_label),
    }


@router.get("/studies/{study_id}/kids-story.pdf")
def export_kids_story_pdf(
    study_id: int,
    working: bool = Query(default=False),
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
):
    """História Kids em PDF para importar no Ecclesia (sem IA, sem token).

    Capa, uma página por etapa com a imagem aprovada da cena
    correspondente e página final "Para pensar". Cena sem imagem
    aprovada sai só com texto; o aviso vem do endpoint de prontidão.
    """
    row, content, approved_images, user = _kids_story_context(study_id, working, credentials, db)
    try:
        pdf_bytes, story = build_kids_story_pdf(content, row["passage_label"], approved_images)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    if user:
        _audit(db, user["id"], "study.kids_story_exported", "shared_study", study_id,
               {"cover_missing": story.cover_missing,
                "missing_scenes": [item["scene_index"] for item in story.missing_scenes],
                "working_revision": bool(working)})
        db.commit()
    filename = kids_story_filename(story.title, story.passage_label)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "X-Bereia-Kids-Cover-Missing": "1" if story.cover_missing else "0",
            "X-Bereia-Kids-Missing-Scenes": ",".join(
                str(item["scene_index"]) for item in story.missing_scenes),
        },
    )


@router.get("/studies/{study_id}/ecclesia-package")
def get_ecclesia_package(
        study_id: int, request: Request,
        credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
        db: Session = Depends(get_db)):
    """Manifesto para o Ecclesia importar sem PDF manual.

    Só estudo publicado e compartilhado, nas três faixas: criança vira
    história Kids, jovem/adulto viram lição com exercícios opcionais.
    Conteúdo de leitor por allowlist e só imagens aprovadas, com hash.
    No Ecclesia entra sempre como rascunho aguardando revisão.

    Exportar é administrativo e o pacote carrega o estudo completo:
    visitante não baixa. Vale a chamada servidor->servidor pelo
    endereço local (o Ecclesia roda na mesma máquina e chama
    127.0.0.1:8001; pelo domínio público quem responde é o Caddy, com
    o Host público) ou uma conta editor_admin/superadmin logada.
    """
    host = (request.headers.get("host") or "").strip().lower()
    hostname = host.rsplit("@", 1)[-1].split("]")[0].strip("[")
    if ":" in hostname:
        hostname = hostname.rsplit(":", 1)[0]
    if hostname not in {"127.0.0.1", "localhost", "::1"}:
        user = _optional_approved_user(credentials, db)
        if not (user and set(user["roles"]) & {"editor_admin", "superadmin"}):
            raise HTTPException(
                status_code=403,
                detail="A exportação é administrativa e fica com a equipe editorial.")
    row = db.execute(text("""
        SELECT s.id, s.title, s.passage_label, s.published_at,
               sr.version_number, sr.content
        FROM shared_studies s
        JOIN LATERAL (
            SELECT version_number, content FROM study_revisions
            WHERE study_id=s.id
              AND id=COALESCE(s.published_revision_id,
                              (SELECT id FROM study_revisions WHERE study_id=s.id
                               ORDER BY version_number DESC LIMIT 1))
        ) sr ON TRUE
        WHERE s.id=:id AND s.status='published' AND s.visibility='shared'
          AND s.deleted_at IS NULL
    """), {"id": study_id}).mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="Estudo publicado não encontrado.")
    content = dict(row["content"] or {})
    content.setdefault("title", row["title"])
    content.setdefault("passage_label", row["passage_label"])
    public_url = (os.environ.get("BEREIA_PUBLIC_URL")
                  or "https://bereia.hopto.org").rstrip("/")
    return build_ecclesia_package(
        study_id=row["id"], title=row["title"],
        passage_label=row["passage_label"],
        version_number=row["version_number"],
        published_at=row["published_at"], content=content,
        approved_images=_approved_image_paths(db, study_id),
        public_base_url=public_url)


# Regra de visibilidade pública do mapa (compartilhada pela lista e pelo
# arquivo): vale o mapa aprovado vinculado à revisão publicada. Se a revisão
# publicada ainda não tem mapa aprovado, um mapa GERADO e aprovado na revisão
# de trabalho também aparece — ele passou pela aprovação editorial própria e
# não substitui nada que esteja no ar (era o caso do mapa aprovado na
# manutenção e invisível para o visitante). Proposta de CORREÇÃO manual nunca
# entra por essa porta: correção em estudo publicado nasce fora do ar e só
# aparece na republicação, mesmo depois de aprovada. E havendo mapa no ar,
# nenhum mapa de revisão de trabalho o substitui antes da republicação.
_PUBLIC_MAP_VISIBILITY = """
    m.status='approved'
    AND (
        m.revision_id = COALESCE(
            (SELECT published_revision_id FROM shared_studies WHERE id=m.study_id),
            (SELECT id FROM study_revisions WHERE study_id=m.study_id
             ORDER BY version_number DESC LIMIT 1))
        OR (
            COALESCE(m.map_plan->'provenance'->>'origin', '') <> 'manual_point_correction'
            AND NOT EXISTS (
                SELECT 1 FROM study_maps live
                WHERE live.study_id=m.study_id AND live.status='approved'
                  AND live.revision_id = COALESCE(
                        (SELECT published_revision_id FROM shared_studies WHERE id=m.study_id),
                        (SELECT id FROM study_revisions WHERE study_id=m.study_id
                         ORDER BY version_number DESC LIMIT 1)))
        )
    )
"""


@router.get("/studies/{study_id}/maps")
def get_published_study_maps(study_id: int, db: Session = Depends(get_db)):
    """Entrega somente mapas aprovados vinculados a estudos publicados."""
    published=db.execute(text("SELECT 1 FROM shared_studies WHERE id=:id AND status='published' AND visibility='shared'"),
                         {"id":study_id}).scalar()
    if not published:
        raise HTTPException(status_code=404,detail="Estudo publicado não encontrado.")
    rows=db.execute(text(f"""
        SELECT m.id,m.title,m.event_description,m.map_type,m.map_plan,m.model_name,m.storage_filename,m.reviewed_at
        FROM study_maps m
        WHERE m.study_id=:id AND {_PUBLIC_MAP_VISIBILITY}
        ORDER BY (m.revision_id = COALESCE(
                    (SELECT published_revision_id FROM shared_studies WHERE id=:id),
                    (SELECT id FROM study_revisions WHERE study_id=:id
                     ORDER BY version_number DESC LIMIT 1))) DESC,
                 m.reviewed_at DESC NULLS LAST,m.id DESC LIMIT 1
    """),{"id":study_id}).mappings().all()
    return [{**dict(row),"public_url":(f"/api/v1/library/maps/{row['storage_filename']}" if row["storage_filename"] else None)} for row in rows]


@router.get("/maps/{filename}")
def get_approved_study_map(filename: str, db: Session = Depends(get_db)):
    if Path(filename).name != filename:
        raise HTTPException(status_code=404,detail="Mapa não encontrado.")
    row=db.execute(text(f"""
        SELECT m.storage_filename FROM study_maps m
        JOIN shared_studies s ON s.id=m.study_id
        WHERE m.storage_filename=:filename AND {_PUBLIC_MAP_VISIBILITY}
          AND s.status='published' AND s.visibility='shared' LIMIT 1
    """),{"filename":filename}).mappings().first()
    if not row:
        raise HTTPException(status_code=404,detail="Mapa aprovado não encontrado.")
    image_path=Path(__file__).resolve().parents[3] / "storage" / "study-images" / row["storage_filename"]
    if not image_path.is_file():
        raise HTTPException(status_code=404,detail="Arquivo do mapa não encontrado.")
    return FileResponse(image_path,filename=row["storage_filename"],content_disposition_type="inline")


@router.get("/images/{filename}")
def get_approved_study_image(filename: str, w: int | None = Query(default=None),
                             db: Session = Depends(get_db)):
    """Entrega somente arquivos de imagens aprovadas vinculadas a estudos publicados.

    Com ``?w=480`` (320/480/768/1024) entrega miniatura WebP em cache:
    carta de memória e quebra-cabeça não precisam baixar a cena de
    ~1 MB para mostrar ~150 px. Sem ``w``, o original intacto.
    """
    if Path(filename).name != filename:
        raise HTTPException(status_code=404, detail="Imagem não encontrada.")
    row = db.execute(text("""
        SELECT i.storage_filename
        FROM study_images i
        JOIN shared_studies s ON s.id=i.study_id
        WHERE i.storage_filename=:filename
          AND i.status='approved'
          AND s.status='published'
          AND s.visibility='shared'
        LIMIT 1
    """), {"filename": filename}).mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="Imagem aprovada não encontrada.")
    image_path = Path(__file__).resolve().parents[3] / "storage" / "study-images" / row["storage_filename"]
    if not image_path.is_file():
        raise HTTPException(status_code=404, detail="Arquivo de imagem não encontrado no armazenamento.")
    thumb = thumbnail_path(image_path, w) if w else None
    if thumb is not None:
        return FileResponse(thumb, media_type="image/webp",
                            content_disposition_type="inline",
                            headers=CACHE_HEADERS)
    return FileResponse(image_path, filename=row["storage_filename"],
                        content_disposition_type="inline", headers=CACHE_HEADERS)


@router.post("/studies/lookup")
def lookup_study(payload: StudyIdentityRequest, db: Session = Depends(get_db)):
    cache_key = _study_cache_key(payload)
    row = db.execute(text("""
        SELECT id, title, passage_label, status, published_at
        FROM shared_studies WHERE cache_key=:key AND status='published' AND visibility='shared'
    """), {"key": cache_key}).mappings().first()
    return {"found": bool(row), "study": dict(row) if row else None}


@router.post("/studies", status_code=201)
def create_study_draft(payload: StudyDraftRequest, user=Depends(require_permission("studies.create_draft")), db: Session = Depends(get_db)):
    cache_key = _study_cache_key(payload)
    existing = db.execute(text("SELECT id, status, visibility, created_by FROM shared_studies WHERE cache_key=:key"), {"key": cache_key}).mappings().first()
    if existing:
        if existing["status"] == "published" and existing["visibility"] == "shared":
            return {"created": False, "reused": True, "study_id": existing["id"], "status": existing["status"]}
        if existing["created_by"] != user["id"]:
            raise HTTPException(status_code=409, detail="Já existe uma solicitação para este estudo. Ela não está publicada e não pode ser duplicada.")
        return {"created": False, "reused": True, "study_id": existing["id"], "status": existing["status"]}

    version_id = None
    if payload.version_code:
        version_id = db.execute(text("SELECT id FROM bible_versions WHERE code=:code AND is_active=TRUE"), {"code": payload.version_code}).scalar()
        if not version_id:
            raise HTTPException(status_code=422, detail="A tradução informada não está cadastrada ou ativa.")

    study_id = db.execute(text("""
        INSERT INTO shared_studies (cache_key, title, passage_label, version_id, methodology_version,
            prompt_version, theological_scope, created_by, status, visibility)
        VALUES (:cache_key, :title, :passage, :version_id, :methodology, :prompt,
            CAST(:scope AS jsonb), :creator, 'draft', 'private')
        ON CONFLICT (cache_key) DO NOTHING RETURNING id
    """), {"cache_key": cache_key, "title": payload.title, "passage": payload.passage_label,
          "version_id": version_id, "methodology": payload.methodology_version, "prompt": payload.prompt_version,
          "scope": json.dumps(payload.theological_scope), "creator": user["id"]}).scalar()
    if study_id is None:
        concurrent = db.execute(text("SELECT id, status FROM shared_studies WHERE cache_key=:key"), {"key": cache_key}).mappings().one()
        db.commit()
        return {"created": False, "reused": True, "study_id": concurrent["id"], "status": concurrent["status"]}

    revision_id = db.execute(text("""
        INSERT INTO study_revisions (study_id, version_number, content, generated_by_model, generation_metadata, created_by, change_summary)
        VALUES (:study_id, 1, CAST(:content AS jsonb), :model, CAST(:metadata AS jsonb), :creator, 'Criação do rascunho')
        RETURNING id
    """), {"study_id": study_id, "content": json.dumps(payload.content), "model": payload.generated_by_model,
          "metadata": json.dumps({"methodology_version": payload.methodology_version, "prompt_version": payload.prompt_version}),
          "creator": user["id"]}).scalar_one()

    for index, passage_model in enumerate(payload.passages, start=1):
        passage = passage_model.model_dump()
        db.execute(text("""
            INSERT INTO study_passages (study_id, book_id, chapter_start, verse_start, chapter_end, verse_end, position)
            VALUES (:study, :book, :cs, :vs, :ce, :ve, :position)
        """), {"study": study_id, "book": passage["book_id"], "cs": passage["chapter_start"], "vs": passage["verse_start"],
              "ce": passage["chapter_end"], "ve": passage["verse_end"], "position": index})
    _audit(db, user["id"], "study.draft_created", "shared_study", study_id, {"revision_id": revision_id})
    db.commit()
    return {"created": True, "reused": False, "study_id": study_id, "revision_id": revision_id, "status": "draft"}


@router.post("/studies/{study_id}/submit")
def submit_for_review(study_id: int, user=Depends(require_permission("studies.submit_review")), db: Session = Depends(get_db)):
    row = db.execute(text("SELECT id, created_by, status FROM shared_studies WHERE id=:id FOR UPDATE"), {"id": study_id}).mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="Estudo não encontrado.")
    if row["created_by"] != user["id"] and "editor_admin" not in user["roles"] and "superadmin" not in user["roles"]:
        raise HTTPException(status_code=403, detail="Somente o autor ou a equipe editorial pode enviar este estudo.")
    if row["status"] not in ("draft", "changes_requested"):
        raise HTTPException(status_code=409, detail="Este estudo não está em um estado que permita envio para revisão.")
    db.execute(text("UPDATE shared_studies SET status='in_review', updated_at=NOW() WHERE id=:id"), {"id": study_id})
    _audit(db, user["id"], "study.submitted_for_review", "shared_study", study_id)
    db.commit()
    return {"study_id": study_id, "status": "in_review"}


@router.post("/studies/{study_id}/review")
def review_study(study_id: int, payload: ReviewRequest, user=Depends(require_permission("studies.review")), db: Session = Depends(get_db)):
    study = db.execute(text("SELECT id, status, created_by FROM shared_studies WHERE id=:id"), {"id": study_id}).mappings().first()
    if not study:
        raise HTTPException(status_code=404, detail="Estudo não encontrado.")
    if study["status"] != "in_review":
        raise HTTPException(status_code=409, detail="Somente estudos em revisão podem receber parecer.")
    if study["created_by"] == user["id"]:
        raise HTTPException(status_code=403, detail="O autor do estudo não pode revisar o próprio conteúdo.")
    roles = user["roles"]
    specialty_id = None
    if payload.specialty_slug:
        specialty_id = db.execute(text("SELECT id FROM reviewer_specialties WHERE slug=:slug"), {"slug": payload.specialty_slug}).scalar()
        if not specialty_id:
            raise HTTPException(status_code=422, detail="Especialidade não cadastrada.")
    if "reviewer" in roles and "editor_admin" not in roles and "superadmin" not in roles:
        if not specialty_id:
            raise HTTPException(status_code=403, detail="O revisor deve indicar a especialidade em que está avaliando.")
        assigned = db.execute(text("SELECT EXISTS(SELECT 1 FROM user_specialties WHERE user_id=:user AND specialty_id=:specialty)"), {"user": user["id"], "specialty": specialty_id}).scalar_one()
        if not assigned:
            raise HTTPException(status_code=403, detail="Você não possui esta especialidade de revisão.")
    revision = db.execute(text("SELECT id FROM study_revisions WHERE study_id=:id ORDER BY version_number DESC LIMIT 1"), {"id": study_id}).scalar()
    db.execute(text("""
        INSERT INTO study_reviews (study_id, revision_id, reviewer_id, specialty_id, decision, comments)
        VALUES (:study, :revision, :reviewer, :specialty, :decision, :comments)
    """), {"study": study_id, "revision": revision, "reviewer": user["id"], "specialty": specialty_id,
          "decision": payload.decision, "comments": payload.comments})
    if payload.decision == "changes_requested":
        db.execute(text("UPDATE shared_studies SET status='changes_requested', updated_at=NOW() WHERE id=:id"), {"id": study_id})
    elif payload.decision == "rejected":
        db.execute(text("UPDATE shared_studies SET status='archived', updated_at=NOW() WHERE id=:id"), {"id": study_id})
    _audit(db, user["id"], f"study.review_{payload.decision}", "shared_study", study_id, {"specialty": payload.specialty_slug})
    db.commit()
    return {"study_id": study_id, "decision": payload.decision}


@router.post("/studies/{study_id}/publish")
def publish_study(study_id: int, user=Depends(require_permission("studies.publish")), db: Session = Depends(get_db)):
    row = db.execute(text("SELECT id, status FROM shared_studies WHERE id=:id FOR UPDATE"), {"id": study_id}).mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="Estudo não encontrado.")
    if row["status"] != "in_review":
        raise HTTPException(status_code=409, detail="O estudo precisa estar em revisão para ser publicado.")
    latest_revision = db.execute(text("SELECT id FROM study_revisions WHERE study_id=:id ORDER BY version_number DESC LIMIT 1"), {"id": study_id}).scalar()
    approved = db.execute(text("SELECT EXISTS(SELECT 1 FROM study_reviews WHERE study_id=:study AND revision_id=:revision AND decision='approved')"), {"study": study_id, "revision": latest_revision}).scalar_one()
    if not approved:
        raise HTTPException(status_code=409, detail="É necessário ao menos um parecer de aprovação para esta versão antes da publicação.")
    db.execute(text("UPDATE shared_studies SET status='published', visibility='shared', published_by=:user, published_at=NOW(), published_revision_id=:revision, updated_at=NOW() WHERE id=:id"), {"user": user["id"], "id": study_id, "revision": latest_revision})
    _audit(db, user["id"], "study.published", "shared_study", study_id, {"revision_id": latest_revision})
    db.commit()
    return {"study_id": study_id, "status": "published", "visibility": "shared"}


@router.get("/my-notes")
def list_my_notes(user=Depends(get_approved_user), db: Session = Depends(get_db)):
    rows = db.execute(text("SELECT id, study_id, note_title, note_content, created_at, updated_at FROM user_study_notes WHERE user_id=:user ORDER BY updated_at DESC"), {"user": user["id"]}).mappings().all()
    return [dict(row) for row in rows]


@router.post("/studies/{study_id}/notes", status_code=201)
def add_note(study_id: int, payload: NoteRequest, user=Depends(get_approved_user), db: Session = Depends(get_db)):
    exists = db.execute(text("SELECT 1 FROM shared_studies WHERE id=:id AND deleted_at IS NULL AND (status='published' OR created_by=:user)"), {"id": study_id, "user": user["id"]}).first()
    if not exists:
        raise HTTPException(status_code=404, detail="Estudo não encontrado.")
    row = db.execute(text("INSERT INTO user_study_notes (user_id, study_id, note_title, note_content) VALUES (:user, :study, :title, :content) RETURNING id"),
                     {"user": user["id"], "study": study_id, "title": payload.note_title, "content": payload.note_content}).scalar_one()
    db.commit()
    return {"note_id": row, "study_id": study_id}


@router.post("/studies/{study_id}/suggestions", status_code=201)
def suggest_study_change(study_id: int, payload: SuggestionRequest, user=Depends(require_permission("studies.suggest_changes")), db: Session = Depends(get_db)):
    study = db.execute(text("SELECT id FROM shared_studies WHERE id=:id AND status='published'"), {"id": study_id}).mappings().first()
    if not study:
        raise HTTPException(status_code=404, detail="Estudo publicado não encontrado.")
    revision_id = db.execute(text("SELECT id FROM study_revisions WHERE study_id=:id ORDER BY version_number DESC LIMIT 1"), {"id": study_id}).scalar()
    suggestion_id = db.execute(text("""
        INSERT INTO study_change_suggestions (study_id, revision_id, suggested_by, suggestion)
        VALUES (:study, :revision, :user, :suggestion) RETURNING id
    """), {"study": study_id, "revision": revision_id, "user": user["id"], "suggestion": payload.suggestion}).scalar_one()
    _audit(db, user["id"], "study.change_suggested", "study_change_suggestion", suggestion_id)
    db.commit()
    return {"suggestion_id": suggestion_id, "status": "pending"}
