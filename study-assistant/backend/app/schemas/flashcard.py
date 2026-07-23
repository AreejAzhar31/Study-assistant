from uuid import UUID

from pydantic import BaseModel, Field

from app.schemas.common import IDTimestampMixin


class FlashcardBase(BaseModel):
    front: str = Field(min_length=1)
    back: str = Field(min_length=1)
    order_index: int = 0


class FlashcardCreate(FlashcardBase):
    study_pack_id: UUID


class FlashcardUpdate(BaseModel):
    front: str | None = None
    back: str | None = None
    learned: bool | None = None
    favorite: bool | None = None
    order_index: int | None = None


class FlashcardOut(IDTimestampMixin, FlashcardBase):
    study_pack_id: UUID
    learned: bool
    favorite: bool
