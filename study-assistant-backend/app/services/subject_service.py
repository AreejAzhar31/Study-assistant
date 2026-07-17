import uuid

from sqlalchemy.orm import Session

from app.models.subject import Subject
from app.repositories.subject_repository import SubjectRepository
from app.utils.exceptions import ForbiddenError, NotFoundError


class SubjectService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = SubjectRepository(db)

    def list_for_user(self, user_id: uuid.UUID, limit: int, offset: int) -> list[Subject]:
        return self.repo.list(limit=limit, offset=offset, user_id=user_id)

    def get_owned(self, subject_id: uuid.UUID, user_id: uuid.UUID) -> Subject:
        subject = self.repo.get(subject_id)
        if subject is None:
            raise NotFoundError("Subject")
        if subject.user_id != user_id:
            raise ForbiddenError("You do not have access to this subject")
        return subject

    def create(self, user_id: uuid.UUID, **kwargs) -> Subject:
        return self.repo.create(user_id=user_id, **kwargs)

    def update(self, subject_id: uuid.UUID, user_id: uuid.UUID, **kwargs) -> Subject:
        subject = self.get_owned(subject_id, user_id)
        return self.repo.update(subject, **kwargs)

    def delete(self, subject_id: uuid.UUID, user_id: uuid.UUID) -> None:
        subject = self.get_owned(subject_id, user_id)
        self.repo.delete(subject)
