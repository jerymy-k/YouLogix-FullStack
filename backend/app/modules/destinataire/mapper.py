from app.modules.destinataire.models import Destinataire
from app.modules.destinataire.schemas import DestinataireCreate, DestinataireResponse


def to_destinataire_response(destinataire: Destinataire) -> DestinataireResponse:
    return DestinataireResponse.model_validate(destinataire)


def to_destinataire_model(data: DestinataireCreate) -> Destinataire:
    return Destinataire(**data.model_dump())
