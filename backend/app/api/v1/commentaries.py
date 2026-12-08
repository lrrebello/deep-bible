from fastapi import APIRouter, Query
from app.services.theology.catalog import get_commentaries

router = APIRouter(prefix="/commentaries", tags=["Comentários teológicos"])


@router.get("")
def commentaries(passage: str | None = Query(default=None, description="Ex.: Romanos 9")):
    return get_commentaries(passage)
