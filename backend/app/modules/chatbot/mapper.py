from app.modules.chatbot.schemas import ChatResponse


def to_chat_response(question: str, reponse: str) -> ChatResponse:
    return ChatResponse(question=question, reponse=reponse)
