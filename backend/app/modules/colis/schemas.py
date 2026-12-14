import enum

from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field

from app.modules.colis.models import PrioriteColis, StatutColis
from app.modules.zone.schemas import ZoneResponse


class ColisCreate(BaseModel):
    description: str = Field(..., min_length=3, max_length=255, examples=["Carton de livres"])
    poids: float = Field(..., gt=0, le=1000, description="Poids en kg", examples=[2.5])
    ville_destination: str = Field(..., min_length=2, max_length=100, examples=["Casablanca"])
    client_expediteur_id: int = Field(..., gt=0, examples=[1])
    destinataire_id: int = Field(..., gt=0, examples=[1])
    zone_id: int = Field(..., gt=0, examples=[1])
    priorite: PrioriteColis = PrioriteColis.NORMALE


class ColisResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    description: str
    poids: float
    statut: StatutColis
    ville_destination: str
    livreur_id: int | None
    client_expediteur_id: int
    destinataire_id: int
    zone_id: int
    priorite: PrioriteColis


class ColisFilters:
    def __init__(
        self,
        statut: StatutColis | None = Query(None, description="Filtrer par statut"),
        zone_id: int | None = Query(None, gt=0, description="Filtrer par zone"),
        ville_destination: str | None = Query(None, description="Filtrer par ville (partiel)"),
        priorite: PrioriteColis | None = Query(None, description="Filtrer par priorité"),
    ) -> None:
        self.statut = statut
        self.zone_id = zone_id
        self.ville_destination = ville_destination
        self.priorite = priorite


class ColisUpdate(BaseModel):
    description: str | None = Field(None, min_length=3, max_length=255)
    poids: float | None = Field(None, gt=0, le=1000)
    ville_destination: str | None = Field(None, min_length=2, max_length=100)
    destinataire_id: int | None = Field(None, gt=0)
    zone_id: int | None = Field(None, gt=0)
    priorite: PrioriteColis | None = None


class ColisAssign(BaseModel):
    livreur_id: int = Field(..., gt=0, examples=[1])


class ColisStatutUpdate(BaseModel):
    nouveau_statut: StatutColis = Field(..., examples=["collecté"])
    livreur_id: int | None = Field(None, gt=0, description="Livreur qui effectue le changement")


class ColisLivreurResponse(ColisResponse):
    zone: ZoneResponse


class EtatColis(str, enum.Enum):
    EN_COURS = "en_cours"
    LIVRE = "livre"
