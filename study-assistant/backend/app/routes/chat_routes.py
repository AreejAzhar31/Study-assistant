import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.controllers import chat_controller
from app.database.session import get_db
from app.middleware.auth import get_current_user
from app.models.user import User
from app.schemas.chat import ChatMessageCreate, ChatMessageOut, ChatSessionCreate, ChatSessionMemoryUpdate, ChatSessionOut, ChatSessionUpdate

router = APIRouter(prefix="/chat-sessions", tags=["Chat History"])


@router.get("", response_model=list[ChatSessionOut])
def list_sessions(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return chat_controller.list_sessions(current_user, db, limit, offset)


@router.post("", response_model=ChatSessionOut, status_code=201)
def create_session(payload: ChatSessionCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return chat_controller.create_session(payload, current_user, db)


@router.get("/{session_id}", response_model=ChatSessionOut)
def get_session(session_id: uuid.UUID, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return chat_controller.get_session(session_id, current_user, db)


@router.put("/{session_id}", response_model=ChatSessionOut)
def update_session(
    session_id: uuid.UUID,
    payload: ChatSessionUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return chat_controller.update_session(session_id, payload, current_user, db)


@router.patch("/{session_id}/memory", response_model=ChatSessionOut)
def update_memory(
    session_id: uuid.UUID,
    payload: ChatSessionMemoryUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Persists durable facts the AI agent has learned during this conversation
    (e.g. skill level, topics already covered) so they survive an AI service
    restart — this is the backing store for the AI module's session memory.
    """
    return chat_controller.update_memory(session_id, payload, current_user, db)


@router.delete("/{session_id}", status_code=204)
def delete_session(session_id: uuid.UUID, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    chat_controller.delete_session(session_id, current_user, db)


@router.post("/{session_id}/messages", response_model=ChatMessageOut, status_code=201)
def add_message(
    session_id: uuid.UUID,
    payload: ChatMessageCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Stores a message on the session. This does NOT generate an AI reply —
    the AI module should call this endpoint (or the underlying service) once
    per turn: once to store the user's message, and again with role="assistant"
    once it has produced a response.
    """
    return chat_controller.add_message(session_id, payload, current_user, db)


@router.delete("/messages/{message_id}", status_code=204)
def delete_message(message_id: uuid.UUID, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    chat_controller.delete_message(message_id, current_user, db)
