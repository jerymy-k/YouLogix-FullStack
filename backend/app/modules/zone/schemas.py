from pydantic import BaseModel, ConfigDict, Field


class ZoneBase(BaseModel):
    nom: str = Field(..., min_length=2, max_length=100, examples=["Casablanca"])
    code_postal: str = Field(..., pattern=r"^\d{5}$", examples=["20000"])


class ZoneCreate(ZoneBase):
    pass


class ZoneUpdate(BaseModel):
    nom: str | None = Field(None, min_length=2, max_length=100)
    code_postal: str | None = Field(None, pattern=r"^\d{5}$")


class ZoneResponse(ZoneBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
