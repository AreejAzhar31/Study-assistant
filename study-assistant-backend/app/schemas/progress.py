from uuid import UUID

from pydantic import BaseModel, Field

from app.schemas.common import IDTimestampMixin


class ProgressCreate(BaseModel):
    study_pack_id: UUID
    percent_complete: int = Field(default=0, ge=0, le=100)


class ProgressUpdate(BaseModel):
    percent_complete: int = Field(ge=0, le=100)


class ProgressOut(IDTimestampMixin):
    user_id: UUID
    study_pack_id: UUID
    percent_complete: int
