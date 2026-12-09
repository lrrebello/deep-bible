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

app = FastAPI(title=settings.app_name, description="Estudos bíblicos, biblioteca e central editorial.", version="0.5.0")
# TEMPORÁRIO: origem externa liberada para a revisão visual e funcional.
# Remover esta entrada ao concluir a inspeção externa e voltar ao acesso restrito.
origins = [
    settings.frontend_origin,
    "http://127.0.0.1:3000",
    "http://adjesuspn.hopto.org:3000",
]
app.add_middleware(
    CORSMiddleware, allow_origins=origins,
    allow_origin_regex=r"^https?://(?:localhost|127\.0\.0\.1|192\.168\.\d{1,3}\.\d{1,3}|10\.\d{1,3}\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3}):3000$",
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

@app.get("/")
def root():
    return {"application": settings.app_name, "status": "online", "docs": "/docs", "api_prefix": settings.api_v1_prefix}

@app.get("/health")
def health():
    return {"status": "ok"}
