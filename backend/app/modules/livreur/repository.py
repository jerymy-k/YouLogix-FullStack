from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.core.pagination import PaginationParams, paginate
from app.modules.livreur.models import Livreur

ALLOWED_SORT = {"id", "nom", "prenom", "vehicule", "zone_assignee_id"}


class LivreurRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, livreur_id: int) -> Livreur | None:
        return self.db.get(Livreur, livreur_id)

    def list(
        self,
        params: PaginationParams,
        zone_id: int | None = None,
        search: str | None = None,
    ) -> tuple[list[Livreur], int]:
        stmt = select(Livreur)
        if zone_id is not None:
            stmt = stmt.where(Livreur.zone_assignee_id == zone_id)
        if search:
            pattern = f"%{search}%"
            stmt = stmt.where(or_(Livreur.nom.ilike(pattern), Livreur.prenom.ilike(pattern)))
        return paginate(self.db, stmt, Livreur, params, ALLOWED_SORT)

    def create(self, livreur: Livreur) -> Livreur:
        self.db.add(livreur)
        self.db.commit()
        self.db.refresh(livreur)
        return livreur

    def update(self, livreur: Livreur, data: dict) -> Livreur:
        for key, value in data.items():
            setattr(livreur, key, value)
        self.db.commit()
        self.db.refresh(livreur)
        return livreur

    def delete(self, livreur: Livreur) -> None:
        self.db.delete(livreur)
        self.db.commit()
