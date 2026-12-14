from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import setup_logging
from app.db.session import get_db
from app.modules.chatbot.router import router as chatbot_router
from app.modules.client.router import router as client_router
from app.modules.colis.router import router as colis_router
from app.modules.destinataire.router import router as destinataire_router
from app.modules.historique.router import router as historique_router
from app.modules.livreur.router import router as livreur_router
from app.modules.zone.router import router as zone_router

DESCRIPTION = """
API REST de **YouExpress** pour la gestion des livraisons de colis au Maroc.

- Gestion des **clients expéditeurs**, **destinataires**, **livreurs** et **zones**
- Cycle de vie des **colis** : créé → collecté → en stock → en transit → livré
- **Historique** automatique de chaque création et changement de statut
- **Chatbot** de support client basé sur un LLM fine-tuné

Toutes les erreurs suivent le format `{"error": "...", "message": "..."}`.
"""

TAGS = [
    {"name": "Zones", "description": "Zones de livraison (villes, codes postaux)"},
    {"name": "Clients expéditeurs", "description": "Clients qui envoient des colis"},
    {"name": "Destinataires", "description": "Personnes qui reçoivent les colis"},
    {"name": "Livreurs", "description": "Livreurs et leur zone assignée"},
    {"name": "Colis", "description": "Création, suivi, affectation et changement de statut"},
    {"name": "Historique", "description": "Historique des statuts d'un colis"},
    {"name": "Chatbot", "description": "Support client par IA"},
    {"name": "Health", "description": "État de l'API et de la base de données"},
]

settings = get_settings()
setup_logging()

app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description=DESCRIPTION,
    openapi_tags=TAGS,
    debug=settings.DEBUG,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)

app.include_router(zone_router)
app.include_router(client_router)
app.include_router(destinataire_router)
app.include_router(livreur_router)
app.include_router(colis_router)
app.include_router(historique_router)
app.include_router(chatbot_router)


@app.get("/health", tags=["Health"])
def health(db: Session = Depends(get_db)) -> dict[str, str]:
    db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}
