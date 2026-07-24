from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, Field

from app.schemas.common import IDTimestampMixin

CheatSheetKind = Literal["bullets", "table", "code", "formula"]


class CheatSheetBase(BaseModel):
    heading: str = Field(min_length=1, max_length=200)
    kind: CheatSheetKind
    content: dict[str, Any] = Field(default_factory=dict)
    order_index: int = 0


class CheatSheetCreate(CheatSheetBase):
    study_pack_id: UUID


class CheatSheetUpdate(BaseModel):
    heading: str | None = None
    kind: CheatSheetKind | None = None
    content: dict[str, Any] | None = None
    order_index: int | None = None


class CheatSheetOut(IDTimestampMixin, CheatSheetBase):
    study_pack_id: UUID
