from sqlalchemy import select

from app.models.note import Note
from app.repositories.base import BaseRepository


class NoteRepository(BaseRepository[Note]):
    model = Note

    def get_by_study_pack(self, study_pack_id) -> Note | None:
        stmt = select(Note).where(Note.study_pack_id == study_pack_id)
        return self.db.scalars(stmt).first()
