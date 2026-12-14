from fastapi import APIRouter, Depends, Query, status

from app.core.pagination import Page, PaginationParams
from app.core.responses import CONFLICT, NOT_FOUND, VALIDATION
from app.modules.zone.schemas import ZoneCreate, ZoneResponse, ZoneUpdate
from app.modules.zone.service import ZoneService, get_zone_service

router = APIRouter(prefix="/zones", tags=["Zones"], responses={**NOT_FOUND, **VALIDATION})


@router.post(
    "",
    response_model=ZoneResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Créer une zone",
    responses=CONFLICT,
)
def create_zone(data: ZoneCreate, service: ZoneService = Depends(get_zone_service)) -> ZoneResponse:
    return service.create(data)


@router.get("", response_model=Page[ZoneResponse], summary="Lister les zones")
def list_zones(
    params: PaginationParams = Depends(),
    nom: str | None = Query(None, description="Recherche par nom"),
    service: ZoneService = Depends(get_zone_service),
) -> Page[ZoneResponse]:
    return service.list(params, nom)


@router.get("/{zone_id}", response_model=ZoneResponse, summary="Détail d'une zone")
def get_zone(zone_id: int, service: ZoneService = Depends(get_zone_service)) -> ZoneResponse:
    return service.get(zone_id)


@router.patch(
    "/{zone_id}", response_model=ZoneResponse, summary="Modifier une zone", responses=CONFLICT
)
def update_zone(
    zone_id: int, data: ZoneUpdate, service: ZoneService = Depends(get_zone_service)
) -> ZoneResponse:
    return service.update(zone_id, data)


@router.delete(
    "/{zone_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Supprimer une zone",
    responses=CONFLICT,
)
def delete_zone(zone_id: int, service: ZoneService = Depends(get_zone_service)) -> None:
    service.delete(zone_id)
