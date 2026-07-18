import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.controllers import favorite_controller
from app.database.session import get_db
from app.middleware.auth import get_current_user
from app.models.user import User
from app.schemas.common import Message
from app.schemas.favorite import FavoriteCreate, FavoriteOut

router = APIRouter(prefix="/favorites", tags=["Favorites"])


@router.get("", response_model=list[FavoriteOut])
def list_favorites(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return favorite_controller.list_favorites(current_user, db, limit, offset)


@router.post("", response_model=FavoriteOut, status_code=201)
def add_favorite(payload: FavoriteCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return favorite_controller.add_favorite(payload, current_user, db)


@router.post("/toggle/{study_pack_id}", response_model=Message)
def toggle_favorite(study_pack_id: uuid.UUID, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return favorite_controller.toggle_favorite(study_pack_id, current_user, db)


@router.delete("/{favorite_id}", status_code=204)
def remove_favorite(favorite_id: uuid.UUID, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    favorite_controller.remove_favorite(favorite_id, current_user, db)
