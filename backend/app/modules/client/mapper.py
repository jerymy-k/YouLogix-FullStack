from app.modules.client.models import ClientExpediteur
from app.modules.client.schemas import ClientCreate, ClientResponse


def to_client_response(client: ClientExpediteur) -> ClientResponse:
    return ClientResponse.model_validate(client)


def to_client_model(data: ClientCreate) -> ClientExpediteur:
    return ClientExpediteur(**data.model_dump())
