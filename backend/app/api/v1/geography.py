from fastapi import APIRouter, HTTPException
from app.services.geography.catalog import get_route, list_routes
from app.services.geography.coverage import get_geography_coverage, get_geography_source_audit
from app.services.geography.eras import get_atlas_era, list_atlas_eras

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


@router.get("/atlas/eras")
def atlas_eras():
    """Épocas do atlas bíblico (resumo), ligadas às eras da linha do tempo."""
    return list_atlas_eras()


@router.get("/atlas/eras/{era_id}")
def atlas_era_detail(era_id: str):
    """Detalhe da época: territórios esquemáticos, cidades do catálogo e rotas."""
    result = get_atlas_era(era_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Época do atlas não encontrada")
    return result


@router.get("/routes/{route_id}")
def route_detail(route_id: str):
    result = get_route(route_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Rota bíblica não encontrada")
    return result
