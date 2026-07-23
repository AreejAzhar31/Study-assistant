import uuid

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import Uuid

from app.database.base import Base
from app.models.mixins import TimestampMixin, UUIDPKMixin


class Resource(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = "resources"

    study_pack_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("study_packs.id", ondelete="CASCADE"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    type: Mapped[str] = mapped_column(String(20), default="article")  # article | video | pdf | site
    url: Mapped[str] = mapped_column(String(1000), nullable=False)

    study_pack: Mapped["StudyPack"] = relationship(back_populates="resources")
