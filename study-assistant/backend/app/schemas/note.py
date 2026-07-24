from uuid import UUID

from pydantic import BaseModel

from app.schemas.common import IDTimestampMixin


class NoteUpdate(BaseModel):
    content: str


class NoteOut(IDTimestampMixin):
    study_pack_id: UUID
    content: str
