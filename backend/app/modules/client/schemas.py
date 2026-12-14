from pydantic import BaseModel, ConfigDict, EmailStr, Field

PHONE_PATTERN = r"^(\+212|0)[5-7]\d{8}$"


class ClientBase(BaseModel):
    nom: str = Field(..., min_length=2, max_length=100, examples=["Elkerymy"])
    prenom: str = Field(..., min_length=2, max_length=100, examples=["Mohamed"])
    email: EmailStr = Field(..., examples=["mohamed@example.com"])
    telephone: str = Field(..., pattern=PHONE_PATTERN, examples=["0612345678"])
    adresse: str = Field(..., min_length=5, max_length=255, examples=["12 Rue Hassan II, Safi"])


class ClientCreate(ClientBase):
    pass


class ClientUpdate(BaseModel):
    nom: str | None = Field(None, min_length=2, max_length=100)
    prenom: str | None = Field(None, min_length=2, max_length=100)
    email: EmailStr | None = None
    telephone: str | None = Field(None, pattern=PHONE_PATTERN)
    adresse: str | None = Field(None, min_length=5, max_length=255)


class ClientResponse(ClientBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
