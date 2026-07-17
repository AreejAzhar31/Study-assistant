from app.models.chat import ChatMessage, ChatSession
from app.repositories.base import BaseRepository


class ChatSessionRepository(BaseRepository[ChatSession]):
    model = ChatSession


class ChatMessageRepository(BaseRepository[ChatMessage]):
    model = ChatMessage
