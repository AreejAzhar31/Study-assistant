import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.controllers import subject_controller
from app.database.session import get_db
from app.middleware.auth import get_current_user
from app.models.user import User
from app.schemas.subject import SubjectCreate, SubjectOut, SubjectUpdate

router = APIRouter(prefix="/subjects", tags=["Subjects"])


@router.get("", response_model=list[SubjectOut])
def list_subjects(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return subject_controller.list_subjects(current_user, db, limit, offset)


@router.post("", response_model=SubjectOut, status_code=201)
def create_subject(payload: SubjectCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return subject_controller.create_subject(payload, current_user, db)


@router.get("/{subject_id}", response_model=SubjectOut)
def get_subject(subject_id: uuid.UUID, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return subject_controller.get_subject(subject_id, current_user, db)


@router.put("/{subject_id}", response_model=SubjectOut)
def update_subject(
    subject_id: uuid.UUID,
    payload: SubjectUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return subject_controller.update_subject(subject_id, payload, current_user, db)


@router.delete("/{subject_id}", status_code=204)
def delete_subject(subject_id: uuid.UUID, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    subject_controller.delete_subject(subject_id, current_user, db)
