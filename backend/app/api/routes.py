from fastapi import APIRouter
from app.schemas.study import StudyResponse

router = APIRouter()


@router.get("/health", tags=["Sistema"])
async def health():
    return {"status": "ok", "service": "backend"}


@router.get("/studies/demo", response_model=StudyResponse, tags=["Estudos"])
async def demo_study():
    # Conteúdo ilustrativo para validar o contrato entre frontend e backend.
    return {
        "id": "demo-genesis-1-3",
        "title": "Gênesis 1–3",
        "subtitle": "Criação, humanidade e queda",
        "reference": "Gênesis 1–3",
        "summary": "Estudo demonstrativo. O conteúdo deverá ser validado com o texto bíblico e fontes históricas.",
        "themes": [
            {"title": "Criação", "reference": "Gênesis 1", "description": "A narrativa da criação."},
            {"title": "Humanidade", "reference": "Gênesis 2", "description": "A formação do ser humano e o jardim."},
            {"title": "Queda", "reference": "Gênesis 3", "description": "Tentação, desobediência e consequências."},
        ],
        "timeline": [
            {"label": "Criação", "period": "Narrativa de Gênesis 1", "note": "Sequência apresentada no texto."},
            {"label": "Jardim do Éden", "period": "Narrativa de Gênesis 2", "note": "Formação do homem e da mulher."},
            {"label": "Queda", "period": "Narrativa de Gênesis 3", "note": "Desobediência e expulsão do jardim."},
        ],
        "caveat": "A cronologia absoluta e a datação histórica desses relatos são objeto de diferentes interpretações.",
    }
