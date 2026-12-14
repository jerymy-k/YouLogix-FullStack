from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.modules.colis.models import StatutColis


class HistoriqueResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    colis_id: int
    ancien_statut: StatutColis | None
    nouveau_statut: StatutColis
    timestamp: datetime
    livreur_id: int | None
