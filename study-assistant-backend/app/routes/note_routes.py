import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.controllers import note_controller
from app.database.session import get_db
from app.middleware.auth import get_current_user
from app.models.user import User
from app.schemas.note import NoteOut, NoteUpdate

router = APIRouter(prefix="/study-packs/{pack_id}/notes", tags=["Notes"])


@router.get("", response_model=NoteOut)
def get_note(pack_id: uuid.UUID, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return note_controller.get_note(pack_id, current_user, db)


@router.put("", response_model=NoteOut)
def update_note(
    pack_id: uuid.UUID,
    payload: NoteUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return note_controller.update_note(pack_id, payload, current_user, db)


@router.post("/regenerate", response_model=NoteOut)
def regenerate_note(pack_id: uuid.UUID, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Placeholder endpoint — does not call an AI model. See NoteService.regenerate."""
    return note_controller.regenerate_note(pack_id, current_user, db)
