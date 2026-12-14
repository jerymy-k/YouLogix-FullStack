from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.core.pagination import PaginationParams, paginate
from app.modules.destinataire.models import Destinataire

ALLOWED_SORT = {"id", "nom", "prenom", "email"}


class DestinataireRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, destinataire_id: int) -> Destinataire | None:
        return self.db.get(Destinataire, destinataire_id)

    def get_by_email(self, email: str) -> Destinataire | None:
        return self.db.scalar(select(Destinataire).where(Destinataire.email == email))

    def list(
        self, params: PaginationParams, search: str | None = None
    ) -> tuple[list[Destinataire], int]:
        stmt = select(Destinataire)
        if search:
            pattern = f"%{search}%"
            stmt = stmt.where(
                or_(
                    Destinataire.nom.ilike(pattern),
                    Destinataire.prenom.ilike(pattern),
                    Destinataire.email.ilike(pattern),
                )
            )
        return paginate(self.db, stmt, Destinataire, params, ALLOWED_SORT)

    def create(self, destinataire: Destinataire) -> Destinataire:
        self.db.add(destinataire)
        self.db.commit()
        self.db.refresh(destinataire)
        return destinataire

    def update(self, destinataire: Destinataire, data: dict) -> Destinataire:
        for key, value in data.items():
            setattr(destinataire, key, value)
        self.db.commit()
        self.db.refresh(destinataire)
        return destinataire

    def delete(self, destinataire: Destinataire) -> None:
        self.db.delete(destinataire)
        self.db.commit()

    def rollback(self) -> None:
        self.db.rollback()
