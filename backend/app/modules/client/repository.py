from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.core.pagination import PaginationParams, paginate
from app.modules.client.models import ClientExpediteur

ALLOWED_SORT = {"id", "nom", "prenom", "email"}


class ClientRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, client_id: int) -> ClientExpediteur | None:
        return self.db.get(ClientExpediteur, client_id)

    def get_by_email(self, email: str) -> ClientExpediteur | None:
        return self.db.scalar(select(ClientExpediteur).where(ClientExpediteur.email == email))

    def list(
        self, params: PaginationParams, search: str | None = None
    ) -> tuple[list[ClientExpediteur], int]:
        stmt = select(ClientExpediteur)
        if search:
            pattern = f"%{search}%"
            stmt = stmt.where(
                or_(
                    ClientExpediteur.nom.ilike(pattern),
                    ClientExpediteur.prenom.ilike(pattern),
                    ClientExpediteur.email.ilike(pattern),
                )
            )
        return paginate(self.db, stmt, ClientExpediteur, params, ALLOWED_SORT)

    def create(self, client: ClientExpediteur) -> ClientExpediteur:
        self.db.add(client)
        self.db.commit()
        self.db.refresh(client)
        return client

    def update(self, client: ClientExpediteur, data: dict) -> ClientExpediteur:
        for key, value in data.items():
            setattr(client, key, value)
        self.db.commit()
        self.db.refresh(client)
        return client

    def delete(self, client: ClientExpediteur) -> None:
        self.db.delete(client)
        self.db.commit()

    def rollback(self) -> None:
        self.db.rollback()
