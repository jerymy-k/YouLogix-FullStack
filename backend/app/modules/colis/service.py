import logging

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.exceptions import (
    ConflictException,
    InvalidStatusTransitionException,
    NotFoundException,
)
from app.core.pagination import Page, PaginationParams, build_page
from app.db.session import get_db
from app.modules.client.repository import ClientRepository
from app.modules.colis.mapper import (
    to_colis_livreur_response,
    to_colis_model,
    to_colis_response,
)
from app.modules.colis.models import Colis, StatutColis
from app.modules.colis.repository import ColisRepository
from app.modules.colis.schemas import (
    ColisAssign,
    ColisCreate,
    ColisFilters,
    ColisLivreurResponse,  # add to the existing import
    ColisResponse,
    ColisStatutUpdate,
    ColisUpdate,
    EtatColis,  # add to the existing import
)
from app.modules.destinataire.repository import DestinataireRepository
from app.modules.historique.models import HistoriqueStatut
from app.modules.historique.repository import HistoriqueRepository
from app.modules.livreur.repository import LivreurRepository
from app.modules.zone.repository import ZoneRepository

logger = logging.getLogger(__name__)

EDITABLE_STATUTS = {StatutColis.CREE, StatutColis.COLLECTE, StatutColis.EN_STOCK}
DELETABLE_STATUTS = {StatutColis.CREE}
TRANSITIONS: dict[StatutColis, StatutColis | None] = {
    StatutColis.CREE: StatutColis.COLLECTE,
    StatutColis.COLLECTE: StatutColis.EN_STOCK,
    StatutColis.EN_STOCK: StatutColis.EN_TRANSIT,
    StatutColis.EN_TRANSIT: StatutColis.LIVRE,
    StatutColis.LIVRE: None,
}


class ColisService:
    def __init__(
        self,
        repository: ColisRepository,
        historique_repository: HistoriqueRepository,
        client_repository: ClientRepository,
        destinataire_repository: DestinataireRepository,
        zone_repository: ZoneRepository,
        livreur_repository: LivreurRepository,
    ) -> None:
        self.repository = repository
        self.historique_repository = historique_repository
        self.client_repository = client_repository
        self.destinataire_repository = destinataire_repository
        self.zone_repository = zone_repository
        self.livreur_repository = livreur_repository

    def _get_or_404(self, colis_id: int) -> Colis:
        colis = self.repository.get_by_id(colis_id)
        if colis is None:
            raise NotFoundException(f"Colis {colis_id} introuvable")
        return colis

    def _validate_references(self, data: ColisCreate) -> None:
        if self.client_repository.get_by_id(data.client_expediteur_id) is None:
            raise NotFoundException(f"Client expéditeur {data.client_expediteur_id} introuvable")
        if self.destinataire_repository.get_by_id(data.destinataire_id) is None:
            raise NotFoundException(f"Destinataire {data.destinataire_id} introuvable")
        if self.zone_repository.get_by_id(data.zone_id) is None:
            raise NotFoundException(f"Zone {data.zone_id} introuvable")

    def get(self, colis_id: int) -> ColisResponse:
        return to_colis_response(self._get_or_404(colis_id))

    def create(self, data: ColisCreate) -> ColisResponse:
        self._validate_references(data)
        try:
            colis = self.repository.add(to_colis_model(data))
            self.historique_repository.add(
                HistoriqueStatut(
                    colis_id=colis.id,
                    ancien_statut=None,
                    nouveau_statut=colis.statut,
                    livreur_id=None,
                )
            )
            self.repository.commit()
        except Exception:
            self.repository.rollback()
            raise
        self.repository.refresh(colis)
        logger.info(
            "Colis créé: id=%s client=%s destinataire=%s zone=%s",
            colis.id,
            colis.client_expediteur_id,
            colis.destinataire_id,
            colis.zone_id,
        )
        return to_colis_response(colis)

    def list(self, params: PaginationParams, filters: ColisFilters) -> Page[ColisResponse]:
        items, total = self.repository.list(params, filters)
        return build_page([to_colis_response(c) for c in items], total, params)

    def update(self, colis_id: int, data: ColisUpdate) -> ColisResponse:
        colis = self._get_or_404(colis_id)
        if colis.statut not in EDITABLE_STATUTS:
            raise ConflictException(
                f"Colis {colis_id} en statut '{colis.statut.value}', modification impossible"
            )
        changes = data.model_dump(exclude_unset=True)
        if "destinataire_id" in changes and (
            self.destinataire_repository.get_by_id(changes["destinataire_id"]) is None
        ):
            raise NotFoundException(f"Destinataire {changes['destinataire_id']} introuvable")
        if "zone_id" in changes and self.zone_repository.get_by_id(changes["zone_id"]) is None:
            raise NotFoundException(f"Zone {changes['zone_id']} introuvable")
        try:
            colis = self.repository.update(colis, changes)
            self.repository.commit()
        except Exception:
            self.repository.rollback()
            raise
        self.repository.refresh(colis)
        logger.info("Colis modifié: id=%s champs=%s", colis.id, list(changes))
        return to_colis_response(colis)

    def delete(self, colis_id: int) -> None:
        colis = self._get_or_404(colis_id)
        if colis.statut not in DELETABLE_STATUTS:
            raise ConflictException(
                f"Colis {colis_id} en statut '{colis.statut.value}', suppression impossible"
            )
        try:
            self.repository.delete(colis)
            self.repository.commit()
        except Exception:
            self.repository.rollback()
            raise
        logger.info("Colis supprimé: id=%s", colis_id)

    def assign(self, colis_id: int, data: ColisAssign) -> ColisResponse:
        colis = self._get_or_404(colis_id)
        if colis.statut == StatutColis.LIVRE:
            raise ConflictException(f"Colis {colis_id} déjà livré, affectation impossible")
        if self.livreur_repository.get_by_id(data.livreur_id) is None:
            raise NotFoundException(f"Livreur {data.livreur_id} introuvable")
        ancien_livreur = colis.livreur_id
        try:
            colis = self.repository.update(colis, {"livreur_id": data.livreur_id})
            self.repository.commit()
        except Exception:
            self.repository.rollback()
            raise
        self.repository.refresh(colis)
        logger.info(
            "Colis affecté: id=%s livreur=%s (ancien=%s)",
            colis.id,
            data.livreur_id,
            ancien_livreur,
        )
        return to_colis_response(colis)

    def _resolve_livreur(self, colis: Colis, livreur_id: int | None) -> int | None:
        if livreur_id is None:
            return colis.livreur_id
        if self.livreur_repository.get_by_id(livreur_id) is None:
            raise NotFoundException(f"Livreur {livreur_id} introuvable")
        if colis.livreur_id is not None and colis.livreur_id != livreur_id:
            raise ConflictException(
                f"Le colis {colis.id} est assigné au livreur {colis.livreur_id}"
            )
        return livreur_id

    def change_statut(self, colis_id: int, data: ColisStatutUpdate) -> ColisResponse:
        colis = self._get_or_404(colis_id)
        ancien = colis.statut
        attendu = TRANSITIONS[ancien]
        if attendu is None or data.nouveau_statut != attendu:
            suite = f"'{attendu.value}'" if attendu else "aucune (statut final)"
            raise InvalidStatusTransitionException(
                f"Transition '{ancien.value}' → '{data.nouveau_statut.value}' invalide. "
                f"Transition autorisée : {suite}"
            )
        livreur_id = self._resolve_livreur(colis, data.livreur_id)
        try:
            colis = self.repository.update(colis, {"statut": data.nouveau_statut})
            self.historique_repository.add(
                HistoriqueStatut(
                    colis_id=colis.id,
                    ancien_statut=ancien,
                    nouveau_statut=data.nouveau_statut,
                    livreur_id=livreur_id,
                )
            )
            self.repository.commit()
        except Exception:
            self.repository.rollback()
            raise
        self.repository.refresh(colis)
        logger.info(
            "Statut colis changé: id=%s %s -> %s livreur=%s",
            colis.id,
            ancien.value,
            data.nouveau_statut.value,
            livreur_id,
        )
        return to_colis_response(colis)

    def list_by_livreur(
        self, livreur_id: int, params: PaginationParams, statut: StatutColis | None = None
    ) -> Page[ColisLivreurResponse]:
        if self.livreur_repository.get_by_id(livreur_id) is None:
            raise NotFoundException(f"Livreur {livreur_id} introuvable")
        items, total = self.repository.list_by_livreur(livreur_id, params, statut)
        return build_page([to_colis_livreur_response(c) for c in items], total, params)

    def list_by_client(
        self,
        client_id: int,
        params: PaginationParams,
        statut: StatutColis | None = None,
        etat: EtatColis | None = None,
    ) -> Page[ColisResponse]:
        if self.client_repository.get_by_id(client_id) is None:
            raise NotFoundException(f"Client expéditeur {client_id} introuvable")
        items, total = self.repository.list_by_client(client_id, params, statut, etat)
        return build_page([to_colis_response(c) for c in items], total, params)

    def list_by_destinataire(
        self,
        destinataire_id: int,
        params: PaginationParams,
        statut: StatutColis | None = None,
        etat: EtatColis | None = None,
    ) -> Page[ColisResponse]:
        if self.destinataire_repository.get_by_id(destinataire_id) is None:
            raise NotFoundException(f"Destinataire {destinataire_id} introuvable")
        items, total = self.repository.list_by_destinataire(destinataire_id, params, statut, etat)
        return build_page([to_colis_response(c) for c in items], total, params)


def get_colis_service(db: Session = Depends(get_db)) -> ColisService:
    return ColisService(
        ColisRepository(db),
        HistoriqueRepository(db),
        ClientRepository(db),
        DestinataireRepository(db),
        ZoneRepository(db),
        LivreurRepository(db),
    )
