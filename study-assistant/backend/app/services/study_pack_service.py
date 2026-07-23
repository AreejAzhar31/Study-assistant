import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.note import Note
from app.models.subject import Topic
from app.models.study_pack import StudyPack
from app.repositories.study_pack_repository import StudyPackRepository
from app.services.subject_service import SubjectService
from app.utils.exceptions import BadRequestError, ForbiddenError, NotFoundError


class StudyPackService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = StudyPackRepository(db)
        self.subjects = SubjectService(db)

    def list_for_user(self, user_id: uuid.UUID, limit: int, offset: int, subject_id: uuid.UUID | None = None) -> list[StudyPack]:
        return self.repo.list(limit=limit, offset=offset, user_id=user_id, subject_id=subject_id)

    def get_owned(self, pack_id: uuid.UUID, user_id: uuid.UUID) -> StudyPack:
        pack = self.repo.get(pack_id)
        if pack is None:
            raise NotFoundError("Study pack")
        if pack.user_id != user_id:
            raise ForbiddenError("You do not have access to this study pack")
        return pack

    def _resolve_topics(self, topic_ids: list[uuid.UUID], subject_id: uuid.UUID) -> list[Topic]:
        if not topic_ids:
            return []
        stmt = select(Topic).where(Topic.id.in_(topic_ids))
        topics = list(self.db.scalars(stmt).all())
        for t in topics:
            if t.subject_id != subject_id:
                raise BadRequestError("All topics must belong to the selected subject")
        return topics

    def create(self, user_id: uuid.UUID, title: str, subject_id: uuid.UUID, topic_ids: list[uuid.UUID]) -> StudyPack:
        self.subjects.get_owned(subject_id, user_id)  # validates ownership + existence
        topics = self._resolve_topics(topic_ids, subject_id)

        pack = StudyPack(user_id=user_id, subject_id=subject_id, title=title, topics=topics)
        self.db.add(pack)
        self.db.flush()
        self.db.add(Note(study_pack_id=pack.id, content=""))
        self.db.commit()
        self.db.refresh(pack)
        return pack

    def update(
        self,
        pack_id: uuid.UUID,
        user_id: uuid.UUID,
        title: str | None = None,
        subject_id: uuid.UUID | None = None,
        topic_ids: list[uuid.UUID] | None = None,
        progress: int | None = None,
    ) -> StudyPack:
        pack = self.get_owned(pack_id, user_id)

        if subject_id is not None:
            self.subjects.get_owned(subject_id, user_id)
            pack.subject_id = subject_id
        if title is not None:
            pack.title = title
        if progress is not None:
            pack.progress = progress
        if topic_ids is not None:
            pack.topics = self._resolve_topics(topic_ids, pack.subject_id)

        self.db.commit()
        self.db.refresh(pack)
        return pack

    def delete(self, pack_id: uuid.UUID, user_id: uuid.UUID) -> None:
        pack = self.get_owned(pack_id, user_id)
        self.repo.delete(pack)
