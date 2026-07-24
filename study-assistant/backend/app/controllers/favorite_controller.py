import uuid

from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.common import Message
from app.schemas.favorite import FavoriteCreate, FavoriteOut
from app.services.favorite_service import FavoriteService


def list_favorites(user: User, db: Session, limit: int, offset: int) -> list[FavoriteOut]:
    service = FavoriteService(db)
    return [FavoriteOut.model_validate(f) for f in service.list_for_user(user.id, limit, offset)]


def add_favorite(payload: FavoriteCreate, user: User, db: Session) -> FavoriteOut:
    service = FavoriteService(db)
    favorite = service.add(user.id, payload.study_pack_id)
    return FavoriteOut.model_validate(favorite)


def toggle_favorite(study_pack_id: uuid.UUID, user: User, db: Session) -> Message:
    service = FavoriteService(db)
    is_favorite = service.toggle(user.id, study_pack_id)
    return Message(detail="favorited" if is_favorite else "unfavorited")


def remove_favorite(favorite_id: uuid.UUID, user: User, db: Session) -> None:
    service = FavoriteService(db)
    service.remove(favorite_id, user.id)
