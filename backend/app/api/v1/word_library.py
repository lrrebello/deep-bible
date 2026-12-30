"""Biblioteca de palavras/emoji dos jogos infantis (paridade Ecclesia Kids).

A memória completa as cartas a partir daqui: cada palavra pode ter emoji
e/ou imagem enviada pela manutenção editorial. Palavra sem emoji e sem
imagem usa a inicial grande na carta (decisão do frontend). A leitura
pública serve só as ativas, sem login, porque o jogo infantil é público;
a manutenção (inclusive a leitura completa, com inativas) exige
``studies.manage``. Excluir é desativação lógica: a linha fica, some do
público e o arquivo deixa de ser servido, mas nada se perde.
"""
import json
import secrets
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import require_permission
from app.db.session import get_db
from app.services.bible.passage import normalize_text
from app.services.studies.thumbnails import CACHE_HEADERS, thumbnail_path

public_router = APIRouter(prefix="/library", tags=["Biblioteca compartilhada"])
editorial_router = APIRouter(prefix="/editorial", tags=["Central editorial"])

# Mesmo teto do upload manual de imagem de estudo (editorial.py).
MAX_WORD_IMAGE_BYTES = 8_000_000
_IMAGE_TYPES = {"png": "image/png", "jpg": "image/jpeg", "webp": "image/webp"}

_COLUMNS = (
    "id, word, word_normalized, emoji, storage_filename, is_active, "
    "created_by, updated_by, created_at, updated_at"
)


def _storage_root() -> Path:
    return Path(__file__).resolve().parents[3] / "storage" / "word-images"


def _audit(db: Session, actor_id: int, action: str, entity_id: int,
           details: dict | None = None):
    db.execute(text("""
        INSERT INTO audit_logs (actor_user_id, action, entity_type, entity_id, details)
        VALUES (:actor, :action, 'word_image_library', :entity_id, CAST(:details AS jsonb))
    """), {"actor": actor_id, "action": action, "entity_id": str(entity_id),
           "details": json.dumps(details or {}, ensure_ascii=False)})


def _public_item(row) -> dict:
    filename = row["storage_filename"]
    return {
        "word": row["word"],
        "emoji": row["emoji"],
        "image_url": (f"/api/v1/library/word-images/files/{filename}"
                      if filename else None),
    }


def _editorial_item(row) -> dict:
    item = dict(row)
    item["image_url"] = (
        f"/api/v1/library/word-images/files/{item['storage_filename']}"
        if item["storage_filename"] else None)
    return item


def _get_row(db: Session, entry_id: int):
    return db.execute(text(
        f"SELECT {_COLUMNS} FROM word_image_library WHERE id=:id"),
        {"id": entry_id}).mappings().first()


def _clean_word(word: str | None) -> tuple[str, str]:
    """(palavra exibida, chave normalizada); 422 se sobrar nada."""
    display = " ".join(str(word or "").split())
    normalized = normalize_text(display)
    if not display or not normalized:
        raise HTTPException(422, "Informe a palavra da carta.")
    return display, normalized


def _clean_emoji(emoji: str | None) -> str | None:
    cleaned = (emoji or "").strip()
    return cleaned or None


def _conflict(normalized: str) -> HTTPException:
    return HTTPException(
        409, f"Já existe uma palavra cadastrada como “{normalized}” "
             "(a comparação ignora acento e maiúsculas). Edite a existente "
             "em vez de criar outra.")


class WordImageCreatePayload(BaseModel):
    word: str = Field(min_length=1, max_length=120)
    # Texto curto, sem validar grapheme: emoji composto (ZWJ, tom de pele)
    # passa; vazio/null = sem emoji, a carta usa a inicial grande.
    emoji: str | None = Field(default=None, max_length=16)


class WordImagePatchPayload(BaseModel):
    word: str | None = Field(default=None, max_length=120)
    emoji: str | None = Field(default=None, max_length=16)
    is_active: bool | None = None


# ---------------------------------------------------------------- público

@public_router.get("/word-images")
def list_public_word_images(db: Session = Depends(get_db)):
    rows = db.execute(text("""
        SELECT word, emoji, storage_filename FROM word_image_library
        WHERE is_active ORDER BY word_normalized
    """)).mappings().all()
    return [_public_item(row) for row in rows]


@public_router.get("/word-images/files/{filename}")
def get_word_image_file(filename: str, w: int | None = Query(default=None),
                        db: Session = Depends(get_db)):
    """Entrega somente arquivo de palavra ativa da biblioteca.

    ``?w=480`` entrega a miniatura WebP em cache (carta da memória).
    """
    if Path(filename).name != filename:
        raise HTTPException(status_code=404, detail="Imagem não encontrada.")
    row = db.execute(text("""
        SELECT storage_filename FROM word_image_library
        WHERE storage_filename=:filename AND is_active LIMIT 1
    """), {"filename": filename}).mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="Imagem não encontrada.")
    image_path = _storage_root() / row["storage_filename"]
    if not image_path.is_file():
        raise HTTPException(status_code=404,
                            detail="Arquivo de imagem não encontrado no armazenamento.")
    thumb = thumbnail_path(image_path, w) if w else None
    if thumb is not None:
        return FileResponse(thumb, media_type="image/webp",
                            content_disposition_type="inline",
                            headers=CACHE_HEADERS)
    return FileResponse(image_path, filename=row["storage_filename"],
                        content_disposition_type="inline", headers=CACHE_HEADERS)


# --------------------------------------------------------------- editorial

@editorial_router.get("/word-images")
def list_editorial_word_images(
        user=Depends(require_permission("studies.manage")),
        db: Session = Depends(get_db)):
    rows = db.execute(text(
        f"SELECT {_COLUMNS} FROM word_image_library ORDER BY word_normalized")
    ).mappings().all()
    return [_editorial_item(row) for row in rows]


@editorial_router.post("/word-images", status_code=201)
def create_word_image(payload: WordImageCreatePayload,
                      user=Depends(require_permission("studies.manage")),
                      db: Session = Depends(get_db)):
    word, normalized = _clean_word(payload.word)
    emoji = _clean_emoji(payload.emoji)
    existing = db.execute(text(
        "SELECT id FROM word_image_library WHERE word_normalized=:n"),
        {"n": normalized}).first()
    if existing:
        raise _conflict(normalized)
    try:
        entry_id = db.execute(text("""
            INSERT INTO word_image_library
                (word, word_normalized, emoji, created_by, updated_by)
            VALUES (:word, :normalized, :emoji, :user, :user)
            RETURNING id
        """), {"word": word, "normalized": normalized, "emoji": emoji,
               "user": user["id"]}).scalar_one()
        _audit(db, user["id"], "word_image.created", entry_id,
               {"word": word, "word_normalized": normalized, "emoji": emoji})
        db.commit()
    except IntegrityError:
        db.rollback()
        raise _conflict(normalized)
    return _editorial_item(_get_row(db, entry_id))


@editorial_router.patch("/word-images/{entry_id}")
def update_word_image(entry_id: int, payload: WordImagePatchPayload,
                      user=Depends(require_permission("studies.manage")),
                      db: Session = Depends(get_db)):
    row = _get_row(db, entry_id)
    if not row:
        raise HTTPException(404, "Palavra não encontrada na biblioteca.")
    fields = payload.model_fields_set
    word, normalized = row["word"], row["word_normalized"]
    emoji, is_active = row["emoji"], row["is_active"]
    if "word" in fields:
        word, normalized = _clean_word(payload.word)
        if normalized != row["word_normalized"]:
            clash = db.execute(text("""
                SELECT id FROM word_image_library
                WHERE word_normalized=:n AND id<>:id
            """), {"n": normalized, "id": entry_id}).first()
            if clash:
                raise _conflict(normalized)
    if "emoji" in fields:
        emoji = _clean_emoji(payload.emoji)
    if "is_active" in fields:
        if payload.is_active is None:
            raise HTTPException(422, "Informe se a palavra fica ativa ou inativa.")
        is_active = payload.is_active
    try:
        db.execute(text("""
            UPDATE word_image_library
            SET word=:word, word_normalized=:normalized, emoji=:emoji,
                is_active=:is_active, updated_by=:user, updated_at=NOW()
            WHERE id=:id
        """), {"word": word, "normalized": normalized, "emoji": emoji,
               "is_active": is_active, "user": user["id"], "id": entry_id})
        _audit(db, user["id"], "word_image.updated", entry_id,
               {"word": word, "word_normalized": normalized, "emoji": emoji,
                "is_active": is_active})
        db.commit()
    except IntegrityError:
        db.rollback()
        raise _conflict(normalized)
    return _editorial_item(_get_row(db, entry_id))


@editorial_router.delete("/word-images/{entry_id}")
def deactivate_word_image(entry_id: int,
                          user=Depends(require_permission("studies.manage")),
                          db: Session = Depends(get_db)):
    """Desativação lógica: some do público, a linha e o arquivo ficam."""
    row = _get_row(db, entry_id)
    if not row:
        raise HTTPException(404, "Palavra não encontrada na biblioteca.")
    db.execute(text("""
        UPDATE word_image_library
        SET is_active=FALSE, updated_by=:user, updated_at=NOW() WHERE id=:id
    """), {"user": user["id"], "id": entry_id})
    _audit(db, user["id"], "word_image.deactivated", entry_id,
           {"word": row["word"], "word_normalized": row["word_normalized"]})
    db.commit()
    return _editorial_item(_get_row(db, entry_id))


def _image_type(data: bytes) -> tuple[str, str] | None:
    """(extensão, mime) pelos magic bytes; None se não for PNG/JPEG/WebP."""
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return "png", _IMAGE_TYPES["png"]
    if data[:3] == b"\xff\xd8\xff":
        return "jpg", _IMAGE_TYPES["jpg"]
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "webp", _IMAGE_TYPES["webp"]
    return None


@editorial_router.post("/word-images/{entry_id}/upload")
async def upload_word_image(entry_id: int,
                            file: UploadFile = File(...),
                            user=Depends(require_permission("studies.manage")),
                            db: Session = Depends(get_db)):
    row = _get_row(db, entry_id)
    if not row:
        raise HTTPException(404, "Palavra não encontrada na biblioteca.")
    # Lê com teto: um byte além do limite já basta para recusar.
    chunks = []
    total = 0
    while True:
        chunk = await file.read(1_000_000)
        if not chunk:
            break
        total += len(chunk)
        if total > MAX_WORD_IMAGE_BYTES:
            raise HTTPException(
                422, f"Imagem grande demais (limite de "
                     f"{MAX_WORD_IMAGE_BYTES / 1_000_000:.0f} MB). Comprima ou "
                     "reduza a imagem (JPEG ou WebP) e envie de novo. "
                     "Nada foi salvo.")
        chunks.append(chunk)
    image_bytes = b"".join(chunks)
    if not image_bytes:
        raise HTTPException(422, "O arquivo enviado está vazio. Escolha uma "
                                 "imagem PNG, JPEG ou WebP e tente de novo.")
    detected = _image_type(image_bytes)
    if detected is None:
        raise HTTPException(422, "Esse arquivo não é uma imagem PNG, JPEG ou "
                                 "WebP válida. SVG e outros formatos não são "
                                 "aceitos; exporte a imagem em PNG, JPEG ou "
                                 "WebP e envie de novo.")
    extension, mime_type = detected
    declared = (file.content_type or "").strip().lower()
    if declared and declared != "application/octet-stream" and declared != mime_type:
        raise HTTPException(422, f"O arquivo foi declarado como {declared}, mas "
                                 f"o conteúdo é {mime_type}. Envie o arquivo "
                                 "original, sem trocar a extensão.")
    root = _storage_root()
    root.mkdir(parents=True, exist_ok=True)
    filename = f"word-{entry_id}-{secrets.token_hex(8)}.{extension}"
    path = root / filename
    old_filename = row["storage_filename"]
    try:
        path.write_bytes(image_bytes)
        db.execute(text("""
            UPDATE word_image_library
            SET storage_filename=:filename, updated_by=:user, updated_at=NOW()
            WHERE id=:id
        """), {"filename": filename, "user": user["id"], "id": entry_id})
        _audit(db, user["id"], "word_image.image_uploaded", entry_id,
               {"word": row["word"], "word_normalized": row["word_normalized"],
                "storage_filename": filename, "mime_type": mime_type,
                "size_bytes": len(image_bytes),
                "original_filename": Path(file.filename or "").name[:255]})
        db.commit()
    except Exception:
        db.rollback()
        path.unlink(missing_ok=True)
        raise
    # Só depois do commit: o arquivo antigo não é mais referenciado.
    if old_filename and old_filename != filename:
        (root / Path(old_filename).name).unlink(missing_ok=True)
    return _editorial_item(_get_row(db, entry_id))
