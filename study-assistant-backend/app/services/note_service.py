import uuid

from sqlalchemy.orm import Session

from app.models.note import Note
from app.repositories.note_repository import NoteRepository
from app.services.study_pack_service import StudyPackService
from app.utils.exceptions import NotFoundError


class NoteService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = NoteRepository(db)
        self.study_packs = StudyPackService(db)

    def get_for_pack(self, pack_id: uuid.UUID, user_id: uuid.UUID) -> Note:
        self.study_packs.get_owned(pack_id, user_id)
        note = self.repo.get_by_study_pack(pack_id)
        if note is None:
            raise NotFoundError("Note")
        return note

    def update(self, pack_id: uuid.UUID, user_id: uuid.UUID, content: str) -> Note:
        note = self.get_for_pack(pack_id, user_id)
        return self.repo.update(note, content=content)

    def regenerate(self, pack_id: uuid.UUID, user_id: uuid.UUID) -> Note:
        """
        PLACEHOLDER ONLY — does not call an AI model. This endpoint exists so the
        frontend's "Regenerate" button has something to call today. The AI module
        should replace this method's body with a real generation call and persist
        the result the same way (self.repo.update(note, content=...)).
        """
        note = self.get_for_pack(pack_id, user_id)
        placeholder = "Regenerated notes will appear here once the AI module is connected."
        return self.repo.update(note, content=placeholder)
