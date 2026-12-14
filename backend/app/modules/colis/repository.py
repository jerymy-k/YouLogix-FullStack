from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.core.pagination import PaginationParams, paginate
from app.modules.colis.models import Colis, StatutColis
from app.modules.colis.schemas import ColisFilters, EtatColis

ALLOWED_SORT = {"id", "poids", "statut", "ville_destination", "zone_id", "priorite"}


class ColisRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, colis_id: int) -> Colis | None:
        return self.db.get(Colis, colis_id)

    def add(self, colis: Colis) -> Colis:
        self.db.add(colis)
        self.db.flush()
        return colis

    def commit(self) -> None:
        self.db.commit()

    def rollback(self) -> None:
        self.db.rollback()

    def refresh(self, colis: Colis) -> None:
        self.db.refresh(colis)

    def list(self, params: PaginationParams, filters: ColisFilters) -> tuple[list[Colis], int]:
        stmt = select(Colis)
        if filters.statut is not None:
            stmt = stmt.where(Colis.statut == filters.statut)
        if filters.zone_id is not None:
            stmt = stmt.where(Colis.zone_id == filters.zone_id)
        if filters.ville_destination:
            stmt = stmt.where(Colis.ville_destination.ilike(f"%{filters.ville_destination}%"))
        if filters.priorite is not None:
            stmt = stmt.where(Colis.priorite == filters.priorite)
        return paginate(self.db, stmt, Colis, params, ALLOWED_SORT)

    def update(self, colis: Colis, data: dict) -> Colis:
        for key, value in data.items():
            setattr(colis, key, value)
        self.db.flush()
        return colis

    def delete(self, colis: Colis) -> None:
        self.db.delete(colis)
        self.db.flush()

    def list_by_livreur(
        self, livreur_id: int, params: PaginationParams, statut: StatutColis | None = None
    ) -> tuple[list[Colis], int]:
        stmt = select(Colis).options(joinedload(Colis.zone)).where(Colis.livreur_id == livreur_id)
        if statut is not None:
            stmt = stmt.where(Colis.statut == statut)
        return paginate(self.db, stmt, Colis, params, ALLOWED_SORT)

    def list_by_client(
        self,
        client_id: int,
        params: PaginationParams,
        statut: StatutColis | None = None,
        etat: EtatColis | None = None,
    ) -> tuple[list[Colis], int]:
        stmt = select(Colis).where(Colis.client_expediteur_id == client_id)
        if statut is not None:
            stmt = stmt.where(Colis.statut == statut)
        if etat == EtatColis.LIVRE:
            stmt = stmt.where(Colis.statut == StatutColis.LIVRE)
        elif etat == EtatColis.EN_COURS:
            stmt = stmt.where(Colis.statut != StatutColis.LIVRE)
        return paginate(self.db, stmt, Colis, params, ALLOWED_SORT)

    def list_by_destinataire(
        self,
        destinataire_id: int,
        params: PaginationParams,
        statut: StatutColis | None = None,
        etat: EtatColis | None = None,
    ) -> tuple[list[Colis], int]:
        stmt = select(Colis).where(Colis.destinataire_id == destinataire_id)
        if statut is not None:
            stmt = stmt.where(Colis.statut == statut)
        if etat == EtatColis.LIVRE:
            stmt = stmt.where(Colis.statut == StatutColis.LIVRE)
        elif etat == EtatColis.EN_COURS:
            stmt = stmt.where(Colis.statut != StatutColis.LIVRE)
        return paginate(self.db, stmt, Colis, params, ALLOWED_SORT)
