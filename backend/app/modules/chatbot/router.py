from fastapi import APIRouter, Depends

from app.core.responses import UNAVAILABLE, VALIDATION
from app.modules.chatbot.schemas import ChatRequest, ChatResponse
from app.modules.chatbot.service import ChatbotService, get_chatbot_service

router = APIRouter(prefix="/chatbot", tags=["Chatbot"], responses={**VALIDATION, **UNAVAILABLE})


@router.post(
    "",
    response_model=ChatResponse,
    summary="Poser une question au support",
)
async def ask_chatbot(
    data: ChatRequest, service: ChatbotService = Depends(get_chatbot_service)
) -> ChatResponse:
    return await service.ask(data)
