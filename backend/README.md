# YouExpress — API de gestion des livraisons de colis

API REST développée avec **FastAPI** pour **YouExpress**, une entreprise marocaine de livraison de colis à l'échelle nationale.
Elle remplace la gestion manuelle (fichiers Excel, supports papier) par une application centralisée : clients, destinataires, livreurs, zones, colis, suivi des statuts en temps réel et chatbot de support client.

---

## Fonctionnalités

- **Gestion des référentiels** : CRUD complet des zones, clients expéditeurs, destinataires et livreurs.
- **Cycle de vie des colis** : création, modification, suppression, affectation à un livreur et changement de statut
  `créé → collecté → en stock → en transit → livré` (transitions contrôlées).
- **Traçabilité** : chaque création et chaque changement de statut ajoute automatiquement une ligne dans `HistoriqueStatut`.
- **Recherche, filtres, tri et pagination** sur toutes les listes (statut, zone, ville, priorité…).
- **Vues par acteur** : colis d'un livreur (avec zones), d'un client expéditeur (en cours / livrés), d'un destinataire.
- **Chatbot de support** : consomme un LLM déjà déployé (Qwen2.5-1.5B fine-tuné avec LoRA) via son API REST, avec `httpx`.
- **Gestion centralisée des erreurs** : exceptions métier, handlers globaux, réponses cohérentes `{"error", "message"}`.
- **Logs** des actions importantes : création, affectation, changement de statut, appels au chatbot.
- **Documentation OpenAPI / Swagger** générée automatiquement sur `/docs`.

---

## Technologies

| Rôle | Outil |
|---|---|
| Framework API | FastAPI |
| Validation et schémas | Pydantic 2 |
| ORM | SQLAlchemy 2 |
| Base de données | PostgreSQL (driver psycopg 3) |
| Migrations | Alembic |
| Configuration | pydantic-settings (`.env`) |
| Client HTTP (chatbot) | httpx (async) |
| Serveur | Uvicorn |
| Gestion du projet Python | uv |
| Qualité du code | Ruff (PEP 8, imports, formatage) |
| Suivi | Git / GitHub, Jira |

---

## Architecture

Monolithe modulaire organisé **par fonctionnalité** (feature-based), avec une Clean Architecture légère :

```
Router  →  Service  →  Repository  →  Base de données
  HTTP      règles       accès aux
            métier       données
                ↘ Mapper (modèle SQLAlchemy → schéma Pydantic)
```

- **Router** : reçoit la requête HTTP, aucune logique métier.
- **Service** : règles métier (transitions de statut, historique, vérifications, logs).
- **Repository** : requêtes SQLAlchemy uniquement, aucune règle métier.
- **Mapper** : conversion explicite des modèles en schémas de réponse.
- **Injection de dépendances** avec `Depends()` : session de base de données, repositories, services, client LLM.

```
YouLogiX/
├── alembic/                    # migrations de la base de données
│   └── versions/
├── app/
│   ├── main.py                 # création de l'app, routers, handlers
│   ├── core/
│   │   ├── config.py           # Settings (pydantic-settings, .env)
│   │   ├── exceptions.py       # exceptions métier + handlers globaux
│   │   ├── logging.py          # configuration du module logging
│   │   ├── pagination.py       # pagination et tri génériques
│   │   └── responses.py        # schéma d'erreur documenté dans OpenAPI
│   ├── db/
│   │   ├── base.py             # DeclarativeBase
│   │   ├── models.py           # import de tous les modèles (Alembic)
│   │   └── session.py          # engine, SessionLocal, get_db()
│   └── modules/
│       ├── zone/               # chaque module contient :
│       ├── client/             #   router.py, schemas.py, models.py,
│       ├── destinataire/       #   repository.py, service.py, mapper.py
│       ├── livreur/
│       ├── colis/
│       ├── historique/
│       └── chatbot/
├── docs/
│   └── diagramme_classes.drawio   # diagramme de classes UML
├── .env.example
├── alembic.ini
└── pyproject.toml
```

### Modèle de données

Le diagramme de classes UML est dans [`docs/diagramme_classes.drawio`](docs/diagramme_classes.drawio) (à ouvrir avec [draw.io](https://app.diagrams.net) ou l'extension VS Code *Draw.io Integration*).

| Table | Champs principaux |
|---|---|
| `zones` | id, nom, code_postal |
| `clients_expediteurs` | id, nom, prenom, email, telephone, adresse |
| `destinataires` | id, nom, prenom, email, telephone, adresse |
| `livreurs` | id, nom, prenom, telephone, vehicule, zone_assignee_id |
| `colis` | id, description, poids, statut, priorite, ville_destination, livreur_id, client_expediteur_id, destinataire_id, zone_id |
| `historique_statuts` | id, colis_id, ancien_statut, nouveau_statut, timestamp, livreur_id |

---

## Installation

### Prérequis

- Python 3.11+
- [uv](https://docs.astral.sh/uv/)
- PostgreSQL

### 1. Cloner le projet et installer les dépendances

```bash
git clone https://github.com/jerymy-k/YouLogiX.git
cd YouLogiX
uv sync
```

### 2. Configurer l'environnement

Copier le fichier d'exemple puis renseigner les valeurs :

```bash
cp .env.example .env          # Windows : copy .env.example .env
```

| Variable | Description | Exemple |
|---|---|---|
| `APP_NAME` | Nom affiché dans Swagger | `YouExpress API` |
| `DEBUG` | Mode debug (affiche les requêtes SQL) | `False` |
| `DATABASE_URL` | Connexion PostgreSQL | `postgresql+psycopg://postgres:motdepasse@localhost:5432/youexpress` |
| `LLM_API_URL` | URL du modèle déployé | `http://127.0.0.1:7860` |
| `LLM_API_KEY` | Clé d'API du modèle (vide si aucune) | |
| `LLM_MODEL` | Nom de l'endpoint du modèle | `respond` |
| `LLM_TIMEOUT` | Timeout des appels au LLM (secondes) | `120` |
| `LOG_LEVEL` | Niveau de logs | `INFO` |

Le fichier `.env` n'est jamais versionné (il est dans `.gitignore`).

### 3. Créer la base de données et appliquer les migrations

```bash
psql -U postgres -c "CREATE DATABASE youexpress;"
uv run alembic upgrade head
```

### 4. Lancer l'API

```bash
uv run uvicorn app.main:app --reload --reload-dir app
```

- Swagger : http://127.0.0.1:8000/docs
- Vérification : http://127.0.0.1:8000/health

### 5. Lancer le modèle du chatbot

Le chatbot consomme le modèle **Qwen2.5-1.5B-Instruct fine-tuné avec LoRA** du projet [E-Commerce-Support-AI](https://github.com/jerymy-k/E-Commerce-Support-AI), exposé par une application Gradio :

```bash
cd ../E-Commerce-Support-AI
uv run python app/app.py      # http://127.0.0.1:7860
```

L'API l'appelle via l'API REST de Gradio (`/gradio_api/call/v2/respond`) avec `httpx`. Si le modèle n'est pas lancé, `POST /chatbot` renvoie une erreur **503** propre.

---

## Endpoints

| Méthode | Route | Description |
|---|---|---|
| `GET` | `/health` | État de l'API et de la base |
| `POST` `GET` | `/zones` | Créer / lister les zones |
| `GET` `PATCH` `DELETE` | `/zones/{zone_id}` | Détail / modifier / supprimer une zone |
| `POST` `GET` | `/clients` | Créer / lister les clients expéditeurs |
| `GET` `PATCH` `DELETE` | `/clients/{client_id}` | Détail / modifier / supprimer un client |
| `POST` `GET` | `/destinataires` | Créer / lister les destinataires |
| `GET` `PATCH` `DELETE` | `/destinataires/{destinataire_id}` | Détail / modifier / supprimer un destinataire |
| `POST` `GET` | `/livreurs` | Créer / lister les livreurs (filtre par zone) |
| `GET` `PATCH` `DELETE` | `/livreurs/{livreur_id}` | Détail / modifier / supprimer un livreur |
| `POST` `GET` | `/colis` | Créer un colis / lister avec filtres (statut, zone, ville, priorité) |
| `GET` `PATCH` `DELETE` | `/colis/{colis_id}` | Détail / modifier / supprimer un colis |
| `PATCH` | `/colis/{colis_id}/assigner` | Assigner un colis à un livreur |
| `PATCH` | `/colis/{colis_id}/statut` | Changer le statut (historique automatique) |
| `GET` | `/colis/{colis_id}/historique` | Historique complet des statuts |
| `GET` | `/colis/livreur/{livreur_id}` | Colis assignés à un livreur, avec leurs zones |
| `GET` | `/colis/client/{client_id}` | Colis d'un client (`etat=en_cours` ou `livre`) |
| `GET` | `/colis/destinataire/{destinataire_id}` | Colis destinés à un destinataire |
| `POST` | `/chatbot` | Poser une question au support |

Toutes les listes acceptent `page`, `size`, `sort_by` et `order` (`asc` / `desc`).

---

## Règles métier

- Un colis est créé avec le statut **créé**, et une première ligne est ajoutée dans l'historique.
- Les transitions de statut suivent strictement l'ordre `créé → collecté → en stock → en transit → livré` ; toute autre transition renvoie **409**.
- Chaque changement de statut ajoute une ligne `HistoriqueStatut` (ancien statut, nouveau statut, date, livreur), dans la même transaction.
- Un colis n'est modifiable qu'en statut `créé`, `collecté` ou `en stock`, et supprimable uniquement en statut `créé`.
- Un colis livré ne peut plus être réaffecté.
- La suppression d'un colis supprime son historique (cascade).

## Gestion des erreurs

Toutes les erreurs ont le même format :

```json
{ "error": "not_found", "message": "Colis 999 introuvable" }
```

| Code | Cas |
|---|---|
| `404` | Ressource introuvable |
| `409` | Conflit avec une règle métier (email déjà utilisé, transition invalide…) |
| `422` | Données invalides (validation Pydantic) |
| `503` | Modèle du chatbot indisponible ou timeout |

---

## Qualité du code

```bash
uvx ruff check --select E,F,W,I,B --line-length 100 app
uvx ruff format --line-length 100 app
```

---

## Auteur

**Mohamed Elkerymy** — [GitHub](https://github.com/jerymy-k) · [LinkedIn](https://www.linkedin.com/in/mohamed-elkerymy)
