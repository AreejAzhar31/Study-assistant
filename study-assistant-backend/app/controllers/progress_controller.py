import uuid

from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.progress import ProgressCreate, ProgressOut, ProgressUpdate
from app.services.progress_service import ProgressService


def list_progress(user: User, db: Session, limit: int, offset: int) -> list[ProgressOut]:
    service = ProgressService(db)
    return [ProgressOut.model_validate(p) for p in service.list_for_user(user.id, limit, offset)]


def create_progress(payload: ProgressCreate, user: User, db: Session) -> ProgressOut:
    service = ProgressService(db)
    record = service.create(user.id, payload.study_pack_id, payload.percent_complete)
    return ProgressOut.model_validate(record)


def update_progress(study_pack_id: uuid.UUID, payload: ProgressUpdate, user: User, db: Session) -> ProgressOut:
    service = ProgressService(db)
    record = service.upsert(user.id, study_pack_id, payload.percent_complete)
    return ProgressOut.model_validate(record)


def delete_progress(progress_id: uuid.UUID, user: User, db: Session) -> None:
    service = ProgressService(db)
    service.delete(progress_id, user.id)
