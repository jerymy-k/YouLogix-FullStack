from fastapi import APIRouter, Depends, Query, status

from app.core.pagination import Page, PaginationParams
from app.core.responses import CONFLICT, NOT_FOUND, VALIDATION
from app.modules.client.schemas import ClientCreate, ClientResponse, ClientUpdate
from app.modules.client.service import ClientService, get_client_service

router = APIRouter(
    prefix="/clients", tags=["Clients expéditeurs"], responses={**NOT_FOUND, **VALIDATION}
)


@router.post(
    "",
    response_model=ClientResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Créer un client expéditeur",
    responses=CONFLICT,
)
def create_client(
    data: ClientCreate, service: ClientService = Depends(get_client_service)
) -> ClientResponse:
    return service.create(data)


@router.get("", response_model=Page[ClientResponse], summary="Lister les clients expéditeurs")
def list_clients(
    params: PaginationParams = Depends(),
    search: str | None = Query(None, description="Recherche par nom, prénom ou email"),
    service: ClientService = Depends(get_client_service),
) -> Page[ClientResponse]:
    return service.list(params, search)


@router.get("/{client_id}", response_model=ClientResponse, summary="Détail d'un client")
def get_client(
    client_id: int, service: ClientService = Depends(get_client_service)
) -> ClientResponse:
    return service.get(client_id)


@router.patch(
    "/{client_id}", response_model=ClientResponse, summary="Modifier un client", responses=CONFLICT
)
def update_client(
    client_id: int, data: ClientUpdate, service: ClientService = Depends(get_client_service)
) -> ClientResponse:
    return service.update(client_id, data)


@router.delete(
    "/{client_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Supprimer un client",
    responses=CONFLICT,
)
def delete_client(client_id: int, service: ClientService = Depends(get_client_service)) -> None:
    service.delete(client_id)
