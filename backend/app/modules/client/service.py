import logging

from fastapi import Depends
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictException, NotFoundException
from app.core.pagination import Page, PaginationParams, build_page
from app.db.session import get_db
from app.modules.client.mapper import to_client_model, to_client_response
from app.modules.client.models import ClientExpediteur
from app.modules.client.repository import ClientRepository
from app.modules.client.schemas import ClientCreate, ClientResponse, ClientUpdate

logger = logging.getLogger(__name__)


class ClientService:
    def __init__(self, repository: ClientRepository) -> None:
        self.repository = repository

    def _get_or_404(self, client_id: int) -> ClientExpediteur:
        client = self.repository.get_by_id(client_id)
        if client is None:
            raise NotFoundException(f"Client expéditeur {client_id} introuvable")
        return client

    def _ensure_email_free(self, email: str) -> None:
        if self.repository.get_by_email(email):
            raise ConflictException(f"L'email '{email}' est déjà utilisé")

    def get(self, client_id: int) -> ClientResponse:
        return to_client_response(self._get_or_404(client_id))

    def list(self, params: PaginationParams, search: str | None = None) -> Page[ClientResponse]:
        items, total = self.repository.list(params, search)
        return build_page([to_client_response(c) for c in items], total, params)

    def create(self, data: ClientCreate) -> ClientResponse:
        self._ensure_email_free(data.email)
        client = self.repository.create(to_client_model(data))
        logger.info("Client expéditeur créé: id=%s email=%s", client.id, client.email)
        return to_client_response(client)

    def update(self, client_id: int, data: ClientUpdate) -> ClientResponse:
        client = self._get_or_404(client_id)
        changes = data.model_dump(exclude_unset=True)
        if "email" in changes and changes["email"] != client.email:
            self._ensure_email_free(changes["email"])
        client = self.repository.update(client, changes)
        logger.info("Client expéditeur modifié: id=%s", client.id)
        return to_client_response(client)

    def delete(self, client_id: int) -> None:
        client = self._get_or_404(client_id)
        try:
            self.repository.delete(client)
        except IntegrityError:
            self.repository.rollback()
            raise ConflictException("Ce client a des colis, suppression impossible") from None
        logger.info("Client expéditeur supprimé: id=%s", client_id)


def get_client_service(db: Session = Depends(get_db)) -> ClientService:
    return ClientService(ClientRepository(db))
