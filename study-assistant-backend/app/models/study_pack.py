import uuid

from sqlalchemy import Column, ForeignKey, Integer, String, Table
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import Uuid

from app.database.base import Base
from app.models.mixins import TimestampMixin, UUIDPKMixin

study_pack_topics = Table(
    "study_pack_topics",
    Base.metadata,
    Column("study_pack_id", Uuid(as_uuid=True), ForeignKey("study_packs.id", ondelete="CASCADE"), primary_key=True),
    Column("topic_id", Uuid(as_uuid=True), ForeignKey("topics.id", ondelete="CASCADE"), primary_key=True),
)


class StudyPack(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = "study_packs"

    user_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    subject_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    progress: Mapped[int] = mapped_column(Integer, default=0)

    subject: Mapped["Subject"] = relationship(back_populates="study_packs")
    topics: Mapped[list["Topic"]] = relationship(secondary=study_pack_topics, back_populates="study_packs")
    note: Mapped["Note"] = relationship(back_populates="study_pack", uselist=False, cascade="all, delete-orphan")
    flashcards: Mapped[list["Flashcard"]] = relationship(back_populates="study_pack", cascade="all, delete-orphan")
    cheat_sheets: Mapped[list["CheatSheet"]] = relationship(back_populates="study_pack", cascade="all, delete-orphan")
    resources: Mapped[list["Resource"]] = relationship(back_populates="study_pack", cascade="all, delete-orphan")
    favorites: Mapped[list["Favorite"]] = relationship(back_populates="study_pack", cascade="all, delete-orphan")
    progress_records: Mapped[list["Progress"]] = relationship(back_populates="study_pack", cascade="all, delete-orphan")
    chat_sessions: Mapped[list["ChatSession"]] = relationship(back_populates="study_pack")
