from fastapi import APIRouter
from app.services.timeline import get_global_timeline

router = APIRouter(prefix="/timeline", tags=["Linha do tempo histórica"])

@router.get("")
def global_timeline(passage_label: str | None = None):
    """Retorna a cronologia histórica compartilhada e destaca eventos relacionados à passagem."""
    return get_global_timeline(passage_label)
