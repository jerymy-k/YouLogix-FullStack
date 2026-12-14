from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.modules.colis.models import StatutColis, statut_enum


class HistoriqueStatut(Base):
    __tablename__ = "historique_statuts"

    id: Mapped[int] = mapped_column(primary_key=True)
    colis_id: Mapped[int] = mapped_column(ForeignKey("colis.id", ondelete="CASCADE"), index=True)
    ancien_statut: Mapped[StatutColis | None] = mapped_column(statut_enum)
    nouveau_statut: Mapped[StatutColis] = mapped_column(statut_enum)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    livreur_id: Mapped[int | None] = mapped_column(ForeignKey("livreurs.id", ondelete="SET NULL"))
