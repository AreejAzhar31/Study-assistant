import uuid

from sqlalchemy.orm import Session

from app.models.subject import Subject
from app.models.user import User
from app.schemas.subject import SubjectCreate, SubjectOut, SubjectUpdate
from app.services.subject_service import SubjectService


def _to_out(subject: Subject) -> SubjectOut:
    return SubjectOut(
        id=subject.id,
        created_at=subject.created_at,
        updated_at=subject.updated_at,
        user_id=subject.user_id,
        name=subject.name,
        emoji=subject.emoji,
        color=subject.color,
        topic_count=len(subject.topics),
        pack_count=len(subject.study_packs),
    )


def list_subjects(user: User, db: Session, limit: int, offset: int) -> list[SubjectOut]:
    service = SubjectService(db)
    return [_to_out(s) for s in service.list_for_user(user.id, limit, offset)]


def get_subject(subject_id: uuid.UUID, user: User, db: Session) -> SubjectOut:
    service = SubjectService(db)
    return _to_out(service.get_owned(subject_id, user.id))


def create_subject(payload: SubjectCreate, user: User, db: Session) -> SubjectOut:
    service = SubjectService(db)
    subject = service.create(user.id, **payload.model_dump())
    return _to_out(subject)


def update_subject(subject_id: uuid.UUID, payload: SubjectUpdate, user: User, db: Session) -> SubjectOut:
    service = SubjectService(db)
    subject = service.update(subject_id, user.id, **payload.model_dump(exclude_unset=True))
    return _to_out(subject)


def delete_subject(subject_id: uuid.UUID, user: User, db: Session) -> None:
    service = SubjectService(db)
    service.delete(subject_id, user.id)
