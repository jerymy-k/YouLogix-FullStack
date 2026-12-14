from pydantic import BaseModel, ConfigDict, EmailStr, Field

PHONE_PATTERN = r"^(\+212|0)[5-7]\d{8}$"


class DestinataireBase(BaseModel):
    nom: str = Field(..., min_length=2, max_length=100, examples=["Alaoui"])
    prenom: str = Field(..., min_length=2, max_length=100, examples=["Sara"])
    email: EmailStr = Field(..., examples=["sara@example.com"])
    telephone: str = Field(..., pattern=PHONE_PATTERN, examples=["0698765432"])
    adresse: str = Field(
        ..., min_length=5, max_length=255, examples=["45 Bd Zerktouni, Casablanca"]
    )


class DestinataireCreate(DestinataireBase):
    pass


class DestinataireUpdate(BaseModel):
    nom: str | None = Field(None, min_length=2, max_length=100)
    prenom: str | None = Field(None, min_length=2, max_length=100)
    email: EmailStr | None = None
    telephone: str | None = Field(None, pattern=PHONE_PATTERN)
    adresse: str | None = Field(None, min_length=5, max_length=255)


class DestinataireResponse(DestinataireBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
