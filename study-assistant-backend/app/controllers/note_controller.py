import uuid

from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.note import NoteOut, NoteUpdate
from app.services.note_service import NoteService


def get_note(pack_id: uuid.UUID, user: User, db: Session) -> NoteOut:
    service = NoteService(db)
    return NoteOut.model_validate(service.get_for_pack(pack_id, user.id))


def update_note(pack_id: uuid.UUID, payload: NoteUpdate, user: User, db: Session) -> NoteOut:
    service = NoteService(db)
    return NoteOut.model_validate(service.update(pack_id, user.id, payload.content))


def regenerate_note(pack_id: uuid.UUID, user: User, db: Session) -> NoteOut:
    service = NoteService(db)
    return NoteOut.model_validate(service.regenerate(pack_id, user.id))
