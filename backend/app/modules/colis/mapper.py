from app.modules.colis.models import Colis, StatutColis
from app.modules.colis.schemas import ColisCreate, ColisLivreurResponse, ColisResponse


def to_colis_response(colis: Colis) -> ColisResponse:
    return ColisResponse.model_validate(colis)


def to_colis_model(data: ColisCreate) -> Colis:
    return Colis(**data.model_dump(), statut=StatutColis.CREE)


def to_colis_livreur_response(colis: Colis) -> ColisLivreurResponse:
    return ColisLivreurResponse.model_validate(colis)
