from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field

from app.schemas.common import IDTimestampMixin

MessageRole = Literal["user", "assistant"]


class ChatSessionCreate(BaseModel):
    title: str = Field(default="New chat", max_length=200)
    study_pack_id: UUID | None = None


class ChatSessionUpdate(BaseModel):
    title: str | None = None


class ChatMessageCreate(BaseModel):
    role: MessageRole
    content: str = Field(min_length=1)


class ChatMessageOut(BaseModel):
    id: UUID
    session_id: UUID
    role: MessageRole
    content: str
    created_at: datetime

    class Config:
        from_attributes = True


class ChatSessionOut(IDTimestampMixin):
    user_id: UUID
    study_pack_id: UUID | None
    title: str
    messages: list[ChatMessageOut] = Field(default_factory=list)
