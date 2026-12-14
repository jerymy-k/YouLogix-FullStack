import logging

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundException
from app.core.pagination import Page, PaginationParams, build_page
from app.db.session import get_db
from app.modules.livreur.mapper import to_livreur_model, to_livreur_response
from app.modules.livreur.models import Livreur
from app.modules.livreur.repository import LivreurRepository
from app.modules.livreur.schemas import LivreurCreate, LivreurResponse, LivreurUpdate
from app.modules.zone.repository import ZoneRepository

logger = logging.getLogger(__name__)


class LivreurService:
    def __init__(self, repository: LivreurRepository, zone_repository: ZoneRepository) -> None:
        self.repository = repository
        self.zone_repository = zone_repository

    def _get_or_404(self, livreur_id: int) -> Livreur:
        livreur = self.repository.get_by_id(livreur_id)
        if livreur is None:
            raise NotFoundException(f"Livreur {livreur_id} introuvable")
        return livreur

    def _ensure_zone_exists(self, zone_id: int | None) -> None:
        if zone_id is not None and self.zone_repository.get_by_id(zone_id) is None:
            raise NotFoundException(f"Zone {zone_id} introuvable")

    def get(self, livreur_id: int) -> LivreurResponse:
        return to_livreur_response(self._get_or_404(livreur_id))

    def list(
        self,
        params: PaginationParams,
        zone_id: int | None = None,
        search: str | None = None,
    ) -> Page[LivreurResponse]:
        items, total = self.repository.list(params, zone_id, search)
        return build_page([to_livreur_response(livreur) for livreur in items], total, params)

    def create(self, data: LivreurCreate) -> LivreurResponse:
        self._ensure_zone_exists(data.zone_assignee_id)
        livreur = self.repository.create(to_livreur_model(data))
        logger.info("Livreur créé: id=%s zone=%s", livreur.id, livreur.zone_assignee_id)
        return to_livreur_response(livreur)

    def update(self, livreur_id: int, data: LivreurUpdate) -> LivreurResponse:
        livreur = self._get_or_404(livreur_id)
        changes = data.model_dump(exclude_unset=True)
        if "zone_assignee_id" in changes:
            self._ensure_zone_exists(changes["zone_assignee_id"])
        livreur = self.repository.update(livreur, changes)
        logger.info("Livreur modifié: id=%s", livreur.id)
        return to_livreur_response(livreur)

    def delete(self, livreur_id: int) -> None:
        livreur = self._get_or_404(livreur_id)
        self.repository.delete(livreur)
        logger.info("Livreur supprimé: id=%s", livreur_id)


def get_livreur_service(db: Session = Depends(get_db)) -> LivreurService:
    return LivreurService(LivreurRepository(db), ZoneRepository(db))
