from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field

from app.schemas.common import IDTimestampMixin

ResourceType = Literal["article", "video", "pdf", "site"]


class ResourceBase(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    type: ResourceType = "article"
    url: str = Field(min_length=1, max_length=1000)


class ResourceCreate(ResourceBase):
    study_pack_id: UUID


class ResourceUpdate(BaseModel):
    title: str | None = None
    type: ResourceType | None = None
    url: str | None = None


class ResourceOut(IDTimestampMixin, ResourceBase):
    study_pack_id: UUID
