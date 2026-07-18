import uuid

from sqlalchemy.orm import Session

from app.models.subject import Topic
from app.repositories.topic_repository import TopicRepository
from app.services.subject_service import SubjectService
from app.utils.exceptions import NotFoundError


class TopicService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = TopicRepository(db)
        self.subjects = SubjectService(db)

    def list_for_subject(self, subject_id: uuid.UUID, user_id: uuid.UUID, limit: int, offset: int) -> list[Topic]:
        self.subjects.get_owned(subject_id, user_id)  # ownership / existence check
        return self.repo.list(limit=limit, offset=offset, subject_id=subject_id)

    def get_owned(self, topic_id: uuid.UUID, user_id: uuid.UUID) -> Topic:
        topic = self.repo.get(topic_id)
        if topic is None:
            raise NotFoundError("Topic")
        self.subjects.get_owned(topic.subject_id, user_id)
        return topic

    def create(self, user_id: uuid.UUID, subject_id: uuid.UUID, **kwargs) -> Topic:
        self.subjects.get_owned(subject_id, user_id)
        return self.repo.create(subject_id=subject_id, **kwargs)

    def update(self, topic_id: uuid.UUID, user_id: uuid.UUID, **kwargs) -> Topic:
        topic = self.get_owned(topic_id, user_id)
        return self.repo.update(topic, **kwargs)

    def delete(self, topic_id: uuid.UUID, user_id: uuid.UUID) -> None:
        topic = self.get_owned(topic_id, user_id)
        self.repo.delete(topic)
