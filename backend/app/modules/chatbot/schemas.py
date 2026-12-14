from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=2,
        max_length=1000,
        examples=["Que signifie le statut 'en stock' ?"],
    )


class ChatResponse(BaseModel):
    question: str
    reponse: str
