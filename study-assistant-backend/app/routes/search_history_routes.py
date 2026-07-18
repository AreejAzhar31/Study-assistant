import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.controllers import search_history_controller
from app.database.session import get_db
from app.middleware.auth import get_current_user
from app.models.user import User
from app.schemas.search_history import SearchHistoryCreate, SearchHistoryOut

router = APIRouter(prefix="/search-history", tags=["Search History"])


@router.get("", response_model=list[SearchHistoryOut])
def list_search_history(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return search_history_controller.list_search_history(current_user, db, limit, offset)


@router.post("", response_model=SearchHistoryOut, status_code=201)
def create_search_history(payload: SearchHistoryCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return search_history_controller.create_search_history(payload, current_user, db)


@router.delete("/{entry_id}", status_code=204)
def delete_search_history(entry_id: uuid.UUID, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    search_history_controller.delete_search_history(entry_id, current_user, db)


@router.delete("", status_code=204)
def clear_search_history(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    search_history_controller.clear_search_history(current_user, db)
