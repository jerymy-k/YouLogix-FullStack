import logging

from fastapi import Depends
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictException, NotFoundException
from app.core.pagination import Page, PaginationParams, build_page
from app.db.session import get_db
from app.modules.zone.mapper import to_zone_model, to_zone_response
from app.modules.zone.models import Zone
from app.modules.zone.repository import ZoneRepository
from app.modules.zone.schemas import ZoneCreate, ZoneResponse, ZoneUpdate

logger = logging.getLogger(__name__)


class ZoneService:
    def __init__(self, repository: ZoneRepository) -> None:
        self.repository = repository

    def _get_or_404(self, zone_id: int) -> Zone:
        zone = self.repository.get_by_id(zone_id)
        if zone is None:
            raise NotFoundException(f"Zone {zone_id} introuvable")
        return zone

    def get(self, zone_id: int) -> ZoneResponse:
        return to_zone_response(self._get_or_404(zone_id))

    def list(self, params: PaginationParams, nom: str | None = None) -> Page[ZoneResponse]:
        items, total = self.repository.list(params, nom)
        return build_page([to_zone_response(z) for z in items], total, params)

    def create(self, data: ZoneCreate) -> ZoneResponse:
        if self.repository.get_by_nom(data.nom):
            raise ConflictException(f"La zone '{data.nom}' existe déjà")
        zone = self.repository.create(to_zone_model(data))
        logger.info("Zone créée: id=%s nom=%s", zone.id, zone.nom)
        return to_zone_response(zone)

    def update(self, zone_id: int, data: ZoneUpdate) -> ZoneResponse:
        zone = self._get_or_404(zone_id)
        changes = data.model_dump(exclude_unset=True)
        if (
            "nom" in changes
            and changes["nom"] != zone.nom
            and self.repository.get_by_nom(changes["nom"])
        ):
            raise ConflictException(f"La zone '{changes['nom']}' existe déjà")
        zone = self.repository.update(zone, changes)
        logger.info("Zone modifiée: id=%s", zone.id)
        return to_zone_response(zone)

    def delete(self, zone_id: int) -> None:
        zone = self._get_or_404(zone_id)
        try:
            self.repository.delete(zone)
        except IntegrityError:
            self.repository.rollback()
            raise ConflictException("Zone utilisée par des colis, suppression impossible") from None
        logger.info("Zone supprimée: id=%s", zone_id)


def get_zone_service(db: Session = Depends(get_db)) -> ZoneService:
    return ZoneService(ZoneRepository(db))
