from fastapi import APIRouter, Depends, Query, status

from app.core.pagination import Page, PaginationParams
from app.core.responses import NOT_FOUND, VALIDATION
from app.modules.livreur.schemas import LivreurCreate, LivreurResponse, LivreurUpdate
from app.modules.livreur.service import LivreurService, get_livreur_service

router = APIRouter(prefix="/livreurs", tags=["Livreurs"], responses={**NOT_FOUND, **VALIDATION})


@router.post(
    "",
    response_model=LivreurResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Créer un livreur",
)
def create_livreur(
    data: LivreurCreate, service: LivreurService = Depends(get_livreur_service)
) -> LivreurResponse:
    return service.create(data)


@router.get("", response_model=Page[LivreurResponse], summary="Lister les livreurs")
def list_livreurs(
    params: PaginationParams = Depends(),
    zone_id: int | None = Query(None, gt=0, description="Filtrer par zone"),
    search: str | None = Query(None, description="Recherche par nom ou prénom"),
    service: LivreurService = Depends(get_livreur_service),
) -> Page[LivreurResponse]:
    return service.list(params, zone_id, search)


@router.get("/{livreur_id}", response_model=LivreurResponse, summary="Détail d'un livreur")
def get_livreur(
    livreur_id: int, service: LivreurService = Depends(get_livreur_service)
) -> LivreurResponse:
    return service.get(livreur_id)


@router.patch("/{livreur_id}", response_model=LivreurResponse, summary="Modifier un livreur")
def update_livreur(
    livreur_id: int, data: LivreurUpdate, service: LivreurService = Depends(get_livreur_service)
) -> LivreurResponse:
    return service.update(livreur_id, data)


@router.delete(
    "/{livreur_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Supprimer un livreur"
)
def delete_livreur(livreur_id: int, service: LivreurService = Depends(get_livreur_service)) -> None:
    service.delete(livreur_id)
