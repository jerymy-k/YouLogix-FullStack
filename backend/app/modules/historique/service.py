from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundException
from app.db.session import get_db
from app.modules.colis.repository import ColisRepository
from app.modules.historique.mapper import to_historique_response
from app.modules.historique.repository import HistoriqueRepository
from app.modules.historique.schemas import HistoriqueResponse


class HistoriqueService:
    def __init__(self, repository: HistoriqueRepository, colis_repository: ColisRepository) -> None:
        self.repository = repository
        self.colis_repository = colis_repository

    def list_by_colis(self, colis_id: int) -> list[HistoriqueResponse]:
        if self.colis_repository.get_by_id(colis_id) is None:
            raise NotFoundException(f"Colis {colis_id} introuvable")
        return [to_historique_response(e) for e in self.repository.list_by_colis(colis_id)]


def get_historique_service(db: Session = Depends(get_db)) -> HistoriqueService:
    return HistoriqueService(HistoriqueRepository(db), ColisRepository(db))
