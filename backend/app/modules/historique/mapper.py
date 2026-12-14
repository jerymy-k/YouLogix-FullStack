from app.modules.historique.models import HistoriqueStatut
from app.modules.historique.schemas import HistoriqueResponse


def to_historique_response(entry: HistoriqueStatut) -> HistoriqueResponse:
    return HistoriqueResponse.model_validate(entry)
