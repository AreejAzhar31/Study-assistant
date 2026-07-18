from uuid import UUID

from pydantic import BaseModel, Field

from app.schemas.common import IDTimestampMixin


class StudyPackBase(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    subject_id: UUID


class StudyPackCreate(StudyPackBase):
    topic_ids: list[UUID] = Field(default_factory=list)


class StudyPackUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    subject_id: UUID | None = None
    topic_ids: list[UUID] | None = None
    progress: int | None = Field(default=None, ge=0, le=100)


class StudyPackOut(IDTimestampMixin, StudyPackBase):
    user_id: UUID
    progress: int
    topics: list[str] = Field(default_factory=list)
    is_favorite: bool = False
