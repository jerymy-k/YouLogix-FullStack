from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.historique.models import HistoriqueStatut


class HistoriqueRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def add(self, entry: HistoriqueStatut) -> HistoriqueStatut:
        self.db.add(entry)
        self.db.flush()
        return entry

    def list_by_colis(self, colis_id: int) -> list[HistoriqueStatut]:
        stmt = (
            select(HistoriqueStatut)
            .where(HistoriqueStatut.colis_id == colis_id)
            .order_by(HistoriqueStatut.timestamp.asc(), HistoriqueStatut.id.asc())
        )
        return list(self.db.scalars(stmt).all())
