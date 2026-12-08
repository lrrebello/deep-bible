from fastapi import APIRouter, HTTPException
from app.services.geography.catalog import get_route, list_routes

router = APIRouter(prefix="/geography", tags=["Geografia bíblica"])


@router.get("/routes")
def routes():
    return list_routes()


@router.get("/routes/{route_id}")
def route_detail(route_id: str):
    result = get_route(route_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Rota bíblica não encontrada")
    return result
