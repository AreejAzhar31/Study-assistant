import uuid

from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.subject import TopicCreate, TopicOut, TopicUpdate
from app.services.topic_service import TopicService


def list_topics(subject_id: uuid.UUID, user: User, db: Session, limit: int, offset: int) -> list[TopicOut]:
    service = TopicService(db)
    topics = service.list_for_subject(subject_id, user.id, limit, offset)
    return [TopicOut.model_validate(t) for t in topics]


def create_topic(payload: TopicCreate, user: User, db: Session) -> TopicOut:
    service = TopicService(db)
    topic = service.create(user.id, **payload.model_dump())
    return TopicOut.model_validate(topic)


def update_topic(topic_id: uuid.UUID, payload: TopicUpdate, user: User, db: Session) -> TopicOut:
    service = TopicService(db)
    topic = service.update(topic_id, user.id, **payload.model_dump(exclude_unset=True))
    return TopicOut.model_validate(topic)


def delete_topic(topic_id: uuid.UUID, user: User, db: Session) -> None:
    service = TopicService(db)
    service.delete(topic_id, user.id)
