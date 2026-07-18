import uuid

from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import Uuid

from app.database.base import Base
from app.models.mixins import TimestampMixin, UUIDPKMixin


class Favorite(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = "favorites"
    __table_args__ = (UniqueConstraint("user_id", "study_pack_id", name="uq_favorite_user_pack"),)

    user_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    study_pack_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("study_packs.id", ondelete="CASCADE"), nullable=False, index=True)

    user: Mapped["User"] = relationship(back_populates="favorites")
    study_pack: Mapped["StudyPack"] = relationship(back_populates="favorites")
