from uuid import UUID

from pydantic import BaseModel

from app.schemas.common import IDTimestampMixin


class FavoriteCreate(BaseModel):
    study_pack_id: UUID


class FavoriteOut(IDTimestampMixin):
    user_id: UUID
    study_pack_id: UUID
