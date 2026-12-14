import logging

from fastapi import Depends
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictException, NotFoundException
from app.core.pagination import Page, PaginationParams, build_page
from app.db.session import get_db
from app.modules.destinataire.mapper import to_destinataire_model, to_destinataire_response
from app.modules.destinataire.models import Destinataire
from app.modules.destinataire.repository import DestinataireRepository
from app.modules.destinataire.schemas import (
    DestinataireCreate,
    DestinataireResponse,
    DestinataireUpdate,
)

logger = logging.getLogger(__name__)


class DestinataireService:
    def __init__(self, repository: DestinataireRepository) -> None:
        self.repository = repository

    def _get_or_404(self, destinataire_id: int) -> Destinataire:
        destinataire = self.repository.get_by_id(destinataire_id)
        if destinataire is None:
            raise NotFoundException(f"Destinataire {destinataire_id} introuvable")
        return destinataire

    def _ensure_email_free(self, email: str) -> None:
        if self.repository.get_by_email(email):
            raise ConflictException(f"L'email '{email}' est déjà utilisé")

    def get(self, destinataire_id: int) -> DestinataireResponse:
        return to_destinataire_response(self._get_or_404(destinataire_id))

    def list(
        self, params: PaginationParams, search: str | None = None
    ) -> Page[DestinataireResponse]:
        items, total = self.repository.list(params, search)
        return build_page([to_destinataire_response(d) for d in items], total, params)

    def create(self, data: DestinataireCreate) -> DestinataireResponse:
        self._ensure_email_free(data.email)
        destinataire = self.repository.create(to_destinataire_model(data))
        logger.info("Destinataire créé: id=%s email=%s", destinataire.id, destinataire.email)
        return to_destinataire_response(destinataire)

    def update(self, destinataire_id: int, data: DestinataireUpdate) -> DestinataireResponse:
        destinataire = self._get_or_404(destinataire_id)
        changes = data.model_dump(exclude_unset=True)
        if "email" in changes and changes["email"] != destinataire.email:
            self._ensure_email_free(changes["email"])
        destinataire = self.repository.update(destinataire, changes)
        logger.info("Destinataire modifié: id=%s", destinataire.id)
        return to_destinataire_response(destinataire)

    def delete(self, destinataire_id: int) -> None:
        destinataire = self._get_or_404(destinataire_id)
        try:
            self.repository.delete(destinataire)
        except IntegrityError:
            self.repository.rollback()
            raise ConflictException("Ce destinataire a des colis, suppression impossible") from None
        logger.info("Destinataire supprimé: id=%s", destinataire_id)


def get_destinataire_service(db: Session = Depends(get_db)) -> DestinataireService:
    return DestinataireService(DestinataireRepository(db))
