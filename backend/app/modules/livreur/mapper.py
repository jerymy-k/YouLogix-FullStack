from app.modules.livreur.models import Livreur
from app.modules.livreur.schemas import LivreurCreate, LivreurResponse


def to_livreur_response(livreur: Livreur) -> LivreurResponse:
    return LivreurResponse.model_validate(livreur)


def to_livreur_model(data: LivreurCreate) -> Livreur:
    return Livreur(**data.model_dump())
