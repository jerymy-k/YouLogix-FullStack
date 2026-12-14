import enum
from typing import TYPE_CHECKING

from sqlalchemy import Enum, Float, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.modules.zone.models import Zone


class StatutColis(str, enum.Enum):
    CREE = "créé"
    COLLECTE = "collecté"
    EN_STOCK = "en stock"
    EN_TRANSIT = "en transit"
    LIVRE = "livré"


statut_enum = Enum(
    StatutColis,
    name="statut_colis",
    values_callable=lambda e: [m.value for m in e],
)


class PrioriteColis(str, enum.Enum):
    NORMALE = "normale"
    URGENTE = "urgente"


class Colis(Base):
    __tablename__ = "colis"

    id: Mapped[int] = mapped_column(primary_key=True)
    description: Mapped[str] = mapped_column(String(255))
    poids: Mapped[float] = mapped_column(Float)
    statut: Mapped[StatutColis] = mapped_column(statut_enum, default=StatutColis.CREE)
    ville_destination: Mapped[str] = mapped_column(String(100), index=True)

    livreur_id: Mapped[int | None] = mapped_column(
        ForeignKey("livreurs.id", ondelete="SET NULL"), index=True
    )
    client_expediteur_id: Mapped[int] = mapped_column(
        ForeignKey("clients_expediteurs.id"), index=True
    )
    destinataire_id: Mapped[int] = mapped_column(ForeignKey("destinataires.id"), index=True)
    zone_id: Mapped[int] = mapped_column(ForeignKey("zones.id"), index=True)
    priorite: Mapped[PrioriteColis] = mapped_column(
        Enum(PrioriteColis, name="priorite_colis", values_callable=lambda e: [m.value for m in e]),
        default=PrioriteColis.NORMALE,
        server_default=PrioriteColis.NORMALE.value,
        index=True,
    )
    zone: Mapped["Zone"] = relationship()
