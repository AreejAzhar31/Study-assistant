import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.controllers import progress_controller
from app.database.session import get_db
from app.middleware.auth import get_current_user
from app.models.user import User
from app.schemas.progress import ProgressCreate, ProgressOut, ProgressUpdate

router = APIRouter(prefix="/progress", tags=["Progress"])


@router.get("", response_model=list[ProgressOut])
def list_progress(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return progress_controller.list_progress(current_user, db, limit, offset)


@router.post("", response_model=ProgressOut, status_code=201)
def create_progress(payload: ProgressCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return progress_controller.create_progress(payload, current_user, db)


@router.put("/{study_pack_id}", response_model=ProgressOut)
def update_progress(
    study_pack_id: uuid.UUID,
    payload: ProgressUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Upserts progress for the given study pack (creates it if it doesn't exist yet)."""
    return progress_controller.update_progress(study_pack_id, payload, current_user, db)


@router.delete("/{progress_id}", status_code=204)
def delete_progress(progress_id: uuid.UUID, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    progress_controller.delete_progress(progress_id, current_user, db)
