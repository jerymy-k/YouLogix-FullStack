from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.pagination import PaginationParams, paginate
from app.modules.zone.models import Zone

ALLOWED_SORT = {"id", "nom", "code_postal"}


class ZoneRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, zone_id: int) -> Zone | None:
        return self.db.get(Zone, zone_id)

    def get_by_nom(self, nom: str) -> Zone | None:
        return self.db.scalar(select(Zone).where(Zone.nom == nom))

    def list(self, params: PaginationParams, nom: str | None = None) -> tuple[list[Zone], int]:
        stmt = select(Zone)
        if nom:
            stmt = stmt.where(Zone.nom.ilike(f"%{nom}%"))
        return paginate(self.db, stmt, Zone, params, ALLOWED_SORT)

    def create(self, zone: Zone) -> Zone:
        self.db.add(zone)
        self.db.commit()
        self.db.refresh(zone)
        return zone

    def update(self, zone: Zone, data: dict) -> Zone:
        for key, value in data.items():
            setattr(zone, key, value)
        self.db.commit()
        self.db.refresh(zone)
        return zone

    def delete(self, zone: Zone) -> None:
        self.db.delete(zone)
        self.db.commit()

    def rollback(self) -> None:
        self.db.rollback()
