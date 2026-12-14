from fastapi import APIRouter, Depends, Query, status

from app.core.pagination import Page, PaginationParams
from app.core.responses import CONFLICT, NOT_FOUND, VALIDATION
from app.modules.destinataire.schemas import (
    DestinataireCreate,
    DestinataireResponse,
    DestinataireUpdate,
)
from app.modules.destinataire.service import DestinataireService, get_destinataire_service

router = APIRouter(
    prefix="/destinataires", tags=["Destinataires"], responses={**NOT_FOUND, **VALIDATION}
)


@router.post(
    "",
    response_model=DestinataireResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Créer un destinataire",
    responses=CONFLICT,
)
def create_destinataire(
    data: DestinataireCreate,
    service: DestinataireService = Depends(get_destinataire_service),
) -> DestinataireResponse:
    return service.create(data)


@router.get("", response_model=Page[DestinataireResponse], summary="Lister les destinataires")
def list_destinataires(
    params: PaginationParams = Depends(),
    search: str | None = Query(None, description="Recherche par nom, prénom ou email"),
    service: DestinataireService = Depends(get_destinataire_service),
) -> Page[DestinataireResponse]:
    return service.list(params, search)


@router.get(
    "/{destinataire_id}", response_model=DestinataireResponse, summary="Détail d'un destinataire"
)
def get_destinataire(
    destinataire_id: int,
    service: DestinataireService = Depends(get_destinataire_service),
) -> DestinataireResponse:
    return service.get(destinataire_id)


@router.patch(
    "/{destinataire_id}",
    response_model=DestinataireResponse,
    summary="Modifier un destinataire",
    responses=CONFLICT,
)
def update_destinataire(
    destinataire_id: int,
    data: DestinataireUpdate,
    service: DestinataireService = Depends(get_destinataire_service),
) -> DestinataireResponse:
    return service.update(destinataire_id, data)


@router.delete(
    "/{destinataire_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Supprimer un destinataire",
    responses=CONFLICT,
)
def delete_destinataire(
    destinataire_id: int,
    service: DestinataireService = Depends(get_destinataire_service),
) -> None:
    service.delete(destinataire_id)
