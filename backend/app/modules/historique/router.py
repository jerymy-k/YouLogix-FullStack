from fastapi import APIRouter, Depends

from app.core.responses import NOT_FOUND
from app.modules.historique.schemas import HistoriqueResponse
from app.modules.historique.service import HistoriqueService, get_historique_service

router = APIRouter(prefix="/colis", tags=["Historique"], responses=NOT_FOUND)


@router.get(
    "/{colis_id}/historique",
    response_model=list[HistoriqueResponse],
    summary="Historique complet des statuts d'un colis",
)
def get_historique_colis(
    colis_id: int, service: HistoriqueService = Depends(get_historique_service)
) -> list[HistoriqueResponse]:
    return service.list_by_colis(colis_id)
