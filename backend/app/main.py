from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.api.v1.studies import router as studies_router
from app.api.v1.geography import router as geography_router
from app.api.v1.commentaries import router as commentaries_router
from app.api.v1.auth import router as auth_router
from app.api.v1.library import router as library_router
from app.api.v1.admin import router as admin_router
from app.api.v1.bible import router as bible_router
from app.api.v1.ai_admin import router as ai_admin_router
from app.api.v1.editorial import router as editorial_router, image_router
from app.api.v1.timeline import router as timeline_router
from app.api.v1.reading_plan import router as reading_plan_router
from app.api.v1.first_steps import router as first_steps_router
from app.api.v1.word_library import (
    editorial_router as word_library_editorial_router,
    public_router as word_library_public_router,
)

app = FastAPI(title=settings.app_name, description="Estudos bíblicos, biblioteca e central editorial.", version="0.5.0")
# CORS fechado por padrão (P0): só FRONTEND_ORIGIN + localhost, mais as
# origens listadas em CORS_ORIGINS no backend/.env (ex.: domínio HTTPS de
# produção). A antiga origem externa temporária em HTTP saiu do código; para
# manter um acesso externo específico, declare-o em CORS_ORIGINS. A regex de
# rede local (celular em casa) só entra com CORS_ALLOW_LAN=true.
_lan_regex = (
    r"^https?://(?:localhost|127\.0\.0\.1|192\.168\.\d{1,3}\.\d{1,3}|10\.\d{1,3}\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3}):3000$"
    if settings.cors_allow_lan
    else None
)
app.add_middleware(
    CORSMiddleware, allow_origins=settings.allowed_cors_origins,
    allow_origin_regex=_lan_regex,
    allow_credentials=True, allow_methods=["*"], allow_headers=["*"],
)
app.include_router(studies_router, prefix=settings.api_v1_prefix)
app.include_router(geography_router, prefix=settings.api_v1_prefix)
app.include_router(commentaries_router, prefix=settings.api_v1_prefix)
app.include_router(auth_router, prefix=settings.api_v1_prefix)
app.include_router(library_router, prefix=settings.api_v1_prefix)
app.include_router(admin_router, prefix=settings.api_v1_prefix)
app.include_router(bible_router, prefix=settings.api_v1_prefix)
app.include_router(ai_admin_router, prefix=settings.api_v1_prefix)
app.include_router(editorial_router, prefix=settings.api_v1_prefix)
app.include_router(image_router, prefix=settings.api_v1_prefix)
app.include_router(timeline_router, prefix=settings.api_v1_prefix)
app.include_router(word_library_public_router, prefix=settings.api_v1_prefix)
app.include_router(word_library_editorial_router, prefix=settings.api_v1_prefix)
app.include_router(reading_plan_router, prefix=settings.api_v1_prefix)
app.include_router(first_steps_router, prefix=settings.api_v1_prefix)

@app.get("/")
def root():
    return {"application": settings.app_name, "status": "online", "docs": "/docs", "api_prefix": settings.api_v1_prefix}

@app.get("/health")
def health():
    return {"status": "ok"}
