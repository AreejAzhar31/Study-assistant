from uuid import UUID

from pydantic import BaseModel, Field

from app.schemas.common import IDTimestampMixin


class SubjectBase(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    emoji: str = Field(default="📘", max_length=10)
    color: str = Field(default="ink", max_length=30)


class SubjectCreate(SubjectBase):
    pass


class SubjectUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=150)
    emoji: str | None = None
    color: str | None = None


class SubjectOut(IDTimestampMixin, SubjectBase):
    user_id: UUID
    topic_count: int = 0
    pack_count: int = 0


class TopicBase(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    order_index: int = 0


class TopicCreate(TopicBase):
    subject_id: UUID


class TopicUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=150)
    order_index: int | None = None


class TopicOut(IDTimestampMixin, TopicBase):
    subject_id: UUID
