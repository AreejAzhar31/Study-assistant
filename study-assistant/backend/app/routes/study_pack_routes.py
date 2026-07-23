import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.controllers import study_pack_controller
from app.database.session import get_db
from app.middleware.auth import get_current_user
from app.models.user import User
from app.schemas.study_pack import StudyPackCreate, StudyPackOut, StudyPackUpdate

router = APIRouter(prefix="/study-packs", tags=["Study Packs"])


@router.get("", response_model=list[StudyPackOut])
def list_study_packs(
    subject_id: uuid.UUID | None = Query(default=None),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return study_pack_controller.list_study_packs(current_user, db, limit, offset, subject_id)


@router.post("", response_model=StudyPackOut, status_code=201)
def create_study_pack(payload: StudyPackCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return study_pack_controller.create_study_pack(payload, current_user, db)


@router.get("/{pack_id}", response_model=StudyPackOut)
def get_study_pack(pack_id: uuid.UUID, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return study_pack_controller.get_study_pack(pack_id, current_user, db)


@router.put("/{pack_id}", response_model=StudyPackOut)
def update_study_pack(
    pack_id: uuid.UUID,
    payload: StudyPackUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return study_pack_controller.update_study_pack(pack_id, payload, current_user, db)


@router.delete("/{pack_id}", status_code=204)
def delete_study_pack(pack_id: uuid.UUID, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    study_pack_controller.delete_study_pack(pack_id, current_user, db)
