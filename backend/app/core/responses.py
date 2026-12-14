from typing import Any

from pydantic import BaseModel, Field


class ErrorResponse(BaseModel):
    error: str = Field(..., examples=["not_found"])
    message: str = Field(..., examples=["Colis 999 introuvable"])
    details: Any | None = Field(None, description="Détails de validation (422 uniquement)")


def _error(description: str) -> dict[str, Any]:
    return {"model": ErrorResponse, "description": description}


NOT_FOUND = {404: _error("Ressource introuvable")}
CONFLICT = {409: _error("Conflit avec une règle métier")}
VALIDATION = {422: _error("Données invalides")}
UNAVAILABLE = {503: _error("Service externe (LLM) indisponible")}
