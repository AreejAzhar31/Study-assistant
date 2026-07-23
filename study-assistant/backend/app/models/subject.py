import uuid

from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import Uuid

from app.database.base import Base
from app.models.mixins import TimestampMixin, UUIDPKMixin


class Subject(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = "subjects"

    user_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    emoji: Mapped[str] = mapped_column(String(10), default="📘")
    color: Mapped[str] = mapped_column(String(30), default="ink")

    owner: Mapped["User"] = relationship(back_populates="subjects")
    topics: Mapped[list["Topic"]] = relationship(back_populates="subject", cascade="all, delete-orphan")
    study_packs: Mapped[list["StudyPack"]] = relationship(back_populates="subject", cascade="all, delete-orphan")


class Topic(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = "topics"

    subject_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    order_index: Mapped[int] = mapped_column(Integer, default=0)

    subject: Mapped["Subject"] = relationship(back_populates="topics")
    study_packs: Mapped[list["StudyPack"]] = relationship(
        secondary="study_pack_topics", back_populates="topics"
    )
