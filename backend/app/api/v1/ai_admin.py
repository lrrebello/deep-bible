from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.security import require_permission
from app.db.session import get_db
from app.services.ai.crypto import decrypt_secret, encrypt_secret
from app.services.ai.client import chat_completion

router = APIRouter(prefix="/admin/ai", tags=["Administração de IA"])

# O Gemini é o gerador de texto padrão (decisão após auditorias cegas de
# precisão em 2026-12-15); Groq e demais provedores seguem configuráveis.
DEFAULT_PROVIDER = "gemini"

PROVIDERS = {
    "gemini": {"name": "Google Gemini (recomendado)", "base_url": "https://generativelanguage.googleapis.com/v1beta/openai", "default_model": "gemini-3.5-flash"},
    "groq": {"name": "Groq", "base_url": "https://api.groq.com/openai/v1", "default_model": "openai/gpt-oss-120b"},
    "openai": {"name": "OpenAI", "base_url": "https://api.openai.com/v1", "default_model": "gpt-4.1-mini"},
    "openai_compatible": {"name": "API compatível com OpenAI", "base_url": "", "default_model": ""},
}

class ProviderUpdate(BaseModel):
    model_name: str = Field(min_length=1, max_length=160)
    api_key: str | None = Field(default=None, max_length=500)
    base_url: str | None = Field(default=None, max_length=500)
    is_active: bool = True
    is_primary: bool = False
    clear_api_key: bool = False


def _safe_row(row):
    return {
        "provider_slug": row["provider_slug"], "display_name": row["display_name"],
        "base_url": row["base_url"], "model_name": row["model_name"],
        "is_active": row["is_active"], "is_primary": row["is_primary"],
        "has_api_key": bool(row["encrypted_api_key"]),
        "masked_api_key": "••••••••" if row["encrypted_api_key"] else "",
        "updated_at": row["updated_at"],
    }


@router.get("/providers")
def list_providers(user=Depends(require_permission("ai.manage")), db: Session = Depends(get_db)):
    rows = db.execute(text("SELECT * FROM ai_provider_configs ORDER BY provider_slug")).mappings().all()
    saved = {row["provider_slug"]: _safe_row(row) for row in rows}
    has_primary = any(row["is_primary"] for row in rows)
    return [{
        "provider_slug": slug, "display_name": meta["name"],
        "base_url": saved.get(slug, {}).get("base_url", meta["base_url"]),
        "model_name": saved.get(slug, {}).get("model_name") or meta["default_model"],
        "is_active": saved.get(slug, {}).get("is_active", False),
        "is_primary": saved.get(slug, {}).get("is_primary", slug == DEFAULT_PROVIDER and not has_primary),
        "has_api_key": saved.get(slug, {}).get("has_api_key", False),
        "masked_api_key": saved.get(slug, {}).get("masked_api_key", ""),
        "updated_at": saved.get(slug, {}).get("updated_at"),
    } for slug, meta in PROVIDERS.items()]


@router.put("/providers/{provider_slug}")
def update_provider(provider_slug: str, payload: ProviderUpdate, actor=Depends(require_permission("ai.manage")), db: Session = Depends(get_db)):
    if provider_slug not in PROVIDERS:
        raise HTTPException(status_code=404, detail="Provedor não reconhecido.")
    current = db.execute(text("SELECT * FROM ai_provider_configs WHERE provider_slug=:slug"), {"slug": provider_slug}).mappings().first()
    if payload.clear_api_key:
        encrypted_key = None
    elif payload.api_key and payload.api_key.strip():
        encrypted_key = encrypt_secret(payload.api_key.strip())
    else:
        encrypted_key = current["encrypted_api_key"] if current else None
    base_url = (payload.base_url or PROVIDERS[provider_slug]["base_url"]).strip()
    if not base_url.startswith("https://"):
        raise HTTPException(status_code=422, detail="A URL do provedor precisa usar HTTPS.")
    if payload.is_active and not encrypted_key:
        raise HTTPException(status_code=422, detail="Informe uma chave de API antes de ativar o provedor.")
    if payload.is_primary and not payload.is_active:
        raise HTTPException(status_code=422, detail="O provedor principal precisa estar ativo.")
    if payload.is_primary:
        db.execute(text("UPDATE ai_provider_configs SET is_primary=FALSE WHERE is_primary=TRUE"))
    db.execute(text("""
        INSERT INTO ai_provider_configs (provider_slug, display_name, base_url, model_name, encrypted_api_key, is_active, is_primary, updated_by, updated_at)
        VALUES (:slug,:name,:url,:model,:key,:active,:primary,:actor,NOW())
        ON CONFLICT (provider_slug) DO UPDATE SET display_name=EXCLUDED.display_name, base_url=EXCLUDED.base_url,
          model_name=EXCLUDED.model_name, encrypted_api_key=EXCLUDED.encrypted_api_key,
          is_active=EXCLUDED.is_active, is_primary=EXCLUDED.is_primary, updated_by=EXCLUDED.updated_by, updated_at=NOW()
    """), {"slug": provider_slug, "name": PROVIDERS[provider_slug]["name"], "url": base_url,
          "model": payload.model_name.strip(), "key": encrypted_key, "active": payload.is_active,
          "primary": payload.is_primary, "actor": actor["id"]})
    db.execute(text("INSERT INTO audit_logs (actor_user_id, action, entity_type, entity_id, details) VALUES (:actor,'ai.provider_updated','ai_provider',:entity,jsonb_build_object('provider',CAST(:provider AS text),'active',CAST(:active AS text),'primary',CAST(:primary AS text)))"),
               {"actor": actor["id"], "entity": provider_slug, "provider": provider_slug, "active": str(payload.is_active), "primary": str(payload.is_primary)})
    db.commit()
    return {"saved": True, "provider_slug": provider_slug, "has_api_key": bool(encrypted_key)}


@router.post("/providers/{provider_slug}/test")
def test_provider(provider_slug: str, actor=Depends(require_permission("ai.manage")), db: Session = Depends(get_db)):
    row = db.execute(text("SELECT * FROM ai_provider_configs WHERE provider_slug=:slug AND is_active=TRUE"), {"slug": provider_slug}).mappings().first()
    if not row or not row["encrypted_api_key"]:
        raise HTTPException(status_code=409, detail="Configure e ative o provedor antes de testar.")
    try:
        key = decrypt_secret(row["encrypted_api_key"])
        answer = chat_completion(row["base_url"], key, row["model_name"], [
            {"role": "system", "content": "Responda apenas OK."},
            {"role": "user", "content": "Teste de conexão."},
        ], timeout=30)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc)[:1200]) from exc
    return {"connected": True, "provider": row["display_name"], "model": row["model_name"], "response_received": bool(answer)}


class BibleApiUpdate(BaseModel):
    api_key: str | None = Field(default=None, max_length=500)
    is_active: bool = True
    clear_api_key: bool = False


@router.get("/bible-api")
def get_bible_api(user=Depends(require_permission("ai.manage")), db: Session = Depends(get_db)):
    row = db.execute(text("SELECT encrypted_api_key,is_active,updated_at FROM bible_api_configs WHERE id=1")).mappings().first()
    return {"has_api_key": bool(row and row["encrypted_api_key"]),
            "masked_api_key": "••••••••" if row and row["encrypted_api_key"] else "",
            "is_active": bool(row and row["is_active"]),
            "updated_at": row["updated_at"] if row else None}


@router.put("/bible-api")
def update_bible_api(payload: BibleApiUpdate, actor=Depends(require_permission("ai.manage")), db: Session = Depends(get_db)):
    current = db.execute(text("SELECT encrypted_api_key FROM bible_api_configs WHERE id=1")).mappings().first()
    if payload.clear_api_key:
        encrypted_key = None
    elif payload.api_key and payload.api_key.strip():
        encrypted_key = encrypt_secret(payload.api_key.strip())
    else:
        encrypted_key = current["encrypted_api_key"] if current else None
    if payload.is_active and not encrypted_key:
        raise HTTPException(status_code=422, detail="Informe a chave da API.Bible antes de ativar.")
    db.execute(text("""
        INSERT INTO bible_api_configs (id, encrypted_api_key, is_active, updated_by, updated_at)
        VALUES (1,:key,:active,:actor,NOW())
        ON CONFLICT (id) DO UPDATE SET encrypted_api_key=EXCLUDED.encrypted_api_key,
          is_active=EXCLUDED.is_active, updated_by=EXCLUDED.updated_by, updated_at=NOW()
    """), {"key": encrypted_key, "active": payload.is_active, "actor": actor["id"]})
    db.execute(text("INSERT INTO audit_logs (actor_user_id, action, entity_type, entity_id, details) VALUES (:actor,'bible_api.updated','bible_api','api_bible',jsonb_build_object('active',CAST(:active AS text)))"),
               {"actor": actor["id"], "active": str(payload.is_active)})
    db.commit()
    return {"saved": True, "has_api_key": bool(encrypted_key)}


@router.post("/bible-api/test")
def test_bible_api(actor=Depends(require_permission("ai.manage")), db: Session = Depends(get_db)):
    from app.services.bible.api_bible import ApiBibleError, test_connection
    try:
        return test_connection(db)
    except ApiBibleError as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc
