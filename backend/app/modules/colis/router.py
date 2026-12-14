from fastapi import APIRouter, Depends, Query, status

from app.core.pagination import Page, PaginationParams
from app.core.responses import CONFLICT, NOT_FOUND, VALIDATION
from app.modules.colis.models import StatutColis
from app.modules.colis.schemas import (
    ColisAssign,
    ColisCreate,
    ColisFilters,
    ColisLivreurResponse,
    ColisResponse,
    ColisStatutUpdate,
    ColisUpdate,
    EtatColis,
)
from app.modules.colis.service import ColisService, get_colis_service

router = APIRouter(prefix="/colis", tags=["Colis"], responses={**NOT_FOUND, **VALIDATION})


@router.post(
    "", response_model=ColisResponse, status_code=status.HTTP_201_CREATED, summary="Créer un colis"
)
def create_colis(
    data: ColisCreate, service: ColisService = Depends(get_colis_service)
) -> ColisResponse:
    return service.create(data)


@router.get("/{colis_id}", response_model=ColisResponse, summary="Détail d'un colis")
def get_colis(colis_id: int, service: ColisService = Depends(get_colis_service)) -> ColisResponse:
    return service.get(colis_id)


@router.get("", response_model=Page[ColisResponse], summary="Lister et filtrer les colis")
def list_colis(
    params: PaginationParams = Depends(),
    filters: ColisFilters = Depends(),
    service: ColisService = Depends(get_colis_service),
) -> Page[ColisResponse]:
    return service.list(params, filters)


@router.patch(
    "/{colis_id}", response_model=ColisResponse, summary="Modifier un colis", responses=CONFLICT
)
def update_colis(
    colis_id: int, data: ColisUpdate, service: ColisService = Depends(get_colis_service)
) -> ColisResponse:
    return service.update(colis_id, data)


@router.delete(
    "/{colis_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Supprimer un colis",
    responses=CONFLICT,
)
def delete_colis(colis_id: int, service: ColisService = Depends(get_colis_service)) -> None:
    service.delete(colis_id)


@router.patch(
    "/{colis_id}/assigner",
    response_model=ColisResponse,
    summary="Assigner un colis à un livreur",
    responses=CONFLICT,
)
def assign_colis(
    colis_id: int, data: ColisAssign, service: ColisService = Depends(get_colis_service)
) -> ColisResponse:
    return service.assign(colis_id, data)


@router.patch(
    "/{colis_id}/statut",
    response_model=ColisResponse,
    summary="Changer le statut d'un colis",
    responses=CONFLICT,
)
def change_statut_colis(
    colis_id: int, data: ColisStatutUpdate, service: ColisService = Depends(get_colis_service)
) -> ColisResponse:
    return service.change_statut(colis_id, data)


@router.get(
    "/client/{client_id}",
    response_model=Page[ColisResponse],
    summary="Colis d'un client expéditeur (en cours / livrés)",
)
def list_colis_client(
    client_id: int,
    params: PaginationParams = Depends(),
    etat: EtatColis | None = Query(None, description="en_cours ou livre"),
    statut: StatutColis | None = Query(None, description="Filtrer par statut exact"),
    service: ColisService = Depends(get_colis_service),
) -> Page[ColisResponse]:
    return service.list_by_client(client_id, params, statut, etat)


@router.get(
    "/destinataire/{destinataire_id}",
    response_model=Page[ColisResponse],
    summary="Colis destinés à un destinataire (suivi du statut)",
)
def list_colis_destinataire(
    destinataire_id: int,
    params: PaginationParams = Depends(),
    etat: EtatColis | None = Query(None, description="en_cours ou livre"),
    statut: StatutColis | None = Query(None, description="Filtrer par statut exact"),
    service: ColisService = Depends(get_colis_service),
) -> Page[ColisResponse]:
    return service.list_by_destinataire(destinataire_id, params, statut, etat)


@router.get(
    "/livreur/{livreur_id}",
    response_model=Page[ColisLivreurResponse],
    summary="Colis assignés à un livreur (avec zones)",
)
def list_colis_livreur(
    livreur_id: int,
    params: PaginationParams = Depends(),
    statut: StatutColis | None = Query(None, description="Filtrer par statut"),
    service: ColisService = Depends(get_colis_service),
) -> Page[ColisLivreurResponse]:
    return service.list_by_livreur(livreur_id, params, statut)
