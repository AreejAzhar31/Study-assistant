import uuid

from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.chat import (
    ChatMessageCreate,
    ChatMessageOut,
    ChatSessionCreate,
    ChatSessionMemoryUpdate,
    ChatSessionOut,
    ChatSessionUpdate,
)
from app.services.chat_service import ChatService


def list_sessions(user: User, db: Session, limit: int, offset: int) -> list[ChatSessionOut]:
    service = ChatService(db)
    return [ChatSessionOut.model_validate(s) for s in service.list_sessions(user.id, limit, offset)]


def get_session(session_id: uuid.UUID, user: User, db: Session) -> ChatSessionOut:
    service = ChatService(db)
    return ChatSessionOut.model_validate(service.get_owned_session(session_id, user.id))


def create_session(payload: ChatSessionCreate, user: User, db: Session) -> ChatSessionOut:
    service = ChatService(db)
    session = service.create_session(user.id, payload.title, payload.study_pack_id)
    return ChatSessionOut.model_validate(session)


def update_session(session_id: uuid.UUID, payload: ChatSessionUpdate, user: User, db: Session) -> ChatSessionOut:
    service = ChatService(db)
    session = service.update_session(session_id, user.id, **payload.model_dump(exclude_unset=True))
    return ChatSessionOut.model_validate(session)


def update_memory(session_id: uuid.UUID, payload: ChatSessionMemoryUpdate, user: User, db: Session) -> ChatSessionOut:
    service = ChatService(db)
    session = service.update_memory(session_id, user.id, payload.memory, payload.merge)
    return ChatSessionOut.model_validate(session)


def delete_session(session_id: uuid.UUID, user: User, db: Session) -> None:
    service = ChatService(db)
    service.delete_session(session_id, user.id)


def add_message(session_id: uuid.UUID, payload: ChatMessageCreate, user: User, db: Session) -> ChatMessageOut:
    service = ChatService(db)
    message = service.add_message(session_id, user.id, payload.role, payload.content)
    return ChatMessageOut.model_validate(message)


def delete_message(message_id: uuid.UUID, user: User, db: Session) -> None:
    service = ChatService(db)
    service.delete_message(message_id, user.id)
