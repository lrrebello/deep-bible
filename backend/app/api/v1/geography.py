from fastapi import APIRouter, HTTPException
from app.services.geography.catalog import get_route, list_routes
from app.services.geography.coverage import get_geography_coverage, get_geography_source_audit

router = APIRouter(prefix="/geography", tags=["Geografia bíblica"])


@router.get("/routes")
def routes():
    return list_routes()


@router.get("/coverage")
def coverage():
    """Inventário cronológico e auditoria de fontes da cartografia bíblica."""
    return {
        "periods": get_geography_coverage(),
        "source_audit": get_geography_source_audit(),
    }


@router.get("/routes/{route_id}")
def route_detail(route_id: str):
    result = get_route(route_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Rota bíblica não encontrada")
    return result
