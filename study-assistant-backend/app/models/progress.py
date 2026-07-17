import uuid

from sqlalchemy import ForeignKey, Integer, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import Uuid

from app.database.base import Base
from app.models.mixins import TimestampMixin, UUIDPKMixin


class Progress(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = "progress"
    __table_args__ = (UniqueConstraint("user_id", "study_pack_id", name="uq_progress_user_pack"),)

    user_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    study_pack_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("study_packs.id", ondelete="CASCADE"), nullable=False, index=True)
    percent_complete: Mapped[int] = mapped_column(Integer, default=0)

    user: Mapped["User"] = relationship(back_populates="progress_records")
    study_pack: Mapped["StudyPack"] = relationship(back_populates="progress_records")
