import uuid

from sqlalchemy.orm import Session

from app.models.chat import ChatMessage, ChatSession
from app.repositories.chat_repository import ChatMessageRepository, ChatSessionRepository
from app.utils.exceptions import NotFoundError


class ChatService:
    def __init__(self, db: Session):
        self.db = db
        self.sessions = ChatSessionRepository(db)
        self.messages = ChatMessageRepository(db)

    def list_sessions(self, user_id: uuid.UUID, limit: int, offset: int) -> list[ChatSession]:
        return self.sessions.list(limit=limit, offset=offset, user_id=user_id)

    def get_owned_session(self, session_id: uuid.UUID, user_id: uuid.UUID) -> ChatSession:
        session = self.sessions.get(session_id)
        if session is None or session.user_id != user_id:
            raise NotFoundError("Chat session")
        return session

    def create_session(self, user_id: uuid.UUID, title: str, study_pack_id: uuid.UUID | None) -> ChatSession:
        return self.sessions.create(user_id=user_id, title=title, study_pack_id=study_pack_id)

    def update_session(self, session_id: uuid.UUID, user_id: uuid.UUID, **kwargs) -> ChatSession:
        session = self.get_owned_session(session_id, user_id)
        return self.sessions.update(session, **kwargs)

    def update_memory(self, session_id: uuid.UUID, user_id: uuid.UUID, memory: dict, merge: bool = True) -> ChatSession:
        session = self.get_owned_session(session_id, user_id)
        new_memory = {**session.memory, **memory} if merge else dict(memory)
        return self.sessions.update(session, memory=new_memory)

    def delete_session(self, session_id: uuid.UUID, user_id: uuid.UUID) -> None:
        session = self.get_owned_session(session_id, user_id)
        self.sessions.delete(session)

    def add_message(self, session_id: uuid.UUID, user_id: uuid.UUID, role: str, content: str) -> ChatMessage:
        session = self.get_owned_session(session_id, user_id)
        message = self.messages.create(session_id=session.id, role=role, content=content)
        # Touch the session so it bubbles to the top of "recent chats".
        self.db.commit()
        return message

    def delete_message(self, message_id: uuid.UUID, user_id: uuid.UUID) -> None:
        message = self.messages.get(message_id)
        if message is None:
            raise NotFoundError("Chat message")
        self.get_owned_session(message.session_id, user_id)  # ownership check
        self.messages.delete(message)
