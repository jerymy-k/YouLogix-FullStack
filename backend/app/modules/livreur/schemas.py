from pydantic import BaseModel, ConfigDict, Field

PHONE_PATTERN = r"^(\+212|0)[5-7]\d{8}$"


class LivreurBase(BaseModel):
    nom: str = Field(..., min_length=2, max_length=100, examples=["Bennani"])
    prenom: str = Field(..., min_length=2, max_length=100, examples=["Youssef"])
    telephone: str = Field(..., pattern=PHONE_PATTERN, examples=["0661122334"])
    vehicule: str = Field(..., min_length=2, max_length=50, examples=["Moto"])
    zone_assignee_id: int | None = Field(None, gt=0, examples=[1])


class LivreurCreate(LivreurBase):
    pass


class LivreurUpdate(BaseModel):
    nom: str | None = Field(None, min_length=2, max_length=100)
    prenom: str | None = Field(None, min_length=2, max_length=100)
    telephone: str | None = Field(None, pattern=PHONE_PATTERN)
    vehicule: str | None = Field(None, min_length=2, max_length=50)
    zone_assignee_id: int | None = Field(None, gt=0)


class LivreurResponse(LivreurBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
