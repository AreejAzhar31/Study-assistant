from uuid import UUID

from pydantic import BaseModel, Field

from app.schemas.common import IDTimestampMixin


class SearchHistoryCreate(BaseModel):
    query: str = Field(min_length=1, max_length=500)


class SearchHistoryOut(IDTimestampMixin):
    user_id: UUID
    query: str
