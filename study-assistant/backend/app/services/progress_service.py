import uuid

from sqlalchemy.orm import Session

from app.models.progress import Progress
from app.repositories.progress_repository import ProgressRepository
from app.services.study_pack_service import StudyPackService
from app.utils.exceptions import ConflictError, NotFoundError


class ProgressService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = ProgressRepository(db)
        self.study_packs = StudyPackService(db)

    def list_for_user(self, user_id: uuid.UUID, limit: int, offset: int) -> list[Progress]:
        return self.repo.list(limit=limit, offset=offset, user_id=user_id)

    def get_owned(self, progress_id: uuid.UUID, user_id: uuid.UUID) -> Progress:
        record = self.repo.get(progress_id)
        if record is None or record.user_id != user_id:
            raise NotFoundError("Progress record")
        return record

    def create(self, user_id: uuid.UUID, study_pack_id: uuid.UUID, percent_complete: int) -> Progress:
        self.study_packs.get_owned(study_pack_id, user_id)
        if self.repo.get_for_user_pack(user_id, study_pack_id):
            raise ConflictError("Progress for this study pack already exists — use update instead")
        return self.repo.create(user_id=user_id, study_pack_id=study_pack_id, percent_complete=percent_complete)

    def upsert(self, user_id: uuid.UUID, study_pack_id: uuid.UUID, percent_complete: int) -> Progress:
        self.study_packs.get_owned(study_pack_id, user_id)
        existing = self.repo.get_for_user_pack(user_id, study_pack_id)
        if existing:
            return self.repo.update(existing, percent_complete=percent_complete)
        return self.repo.create(user_id=user_id, study_pack_id=study_pack_id, percent_complete=percent_complete)

    def delete(self, progress_id: uuid.UUID, user_id: uuid.UUID) -> None:
        record = self.get_owned(progress_id, user_id)
        self.repo.delete(record)
