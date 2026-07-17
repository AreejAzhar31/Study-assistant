import uuid

from sqlalchemy import ForeignKey, Integer, JSON, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import Uuid

from app.database.base import Base
from app.models.mixins import TimestampMixin, UUIDPKMixin


class CheatSheet(UUIDPKMixin, TimestampMixin, Base):
    """A single cheat-sheet section belonging to a study pack (bullets, table, code, or formula)."""

    __tablename__ = "cheat_sheets"

    study_pack_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("study_packs.id", ondelete="CASCADE"), nullable=False, index=True)
    heading: Mapped[str] = mapped_column(String(200), nullable=False)
    kind: Mapped[str] = mapped_column(String(20), nullable=False)  # bullets | table | code | formula
    content: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    order_index: Mapped[int] = mapped_column(Integer, default=0)

    study_pack: Mapped["StudyPack"] = relationship(back_populates="cheat_sheets")
