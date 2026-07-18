import uuid

from sqlalchemy.orm import Session

from app.models.favorite import Favorite
from app.repositories.favorite_repository import FavoriteRepository
from app.services.study_pack_service import StudyPackService
from app.utils.exceptions import ConflictError, NotFoundError


class FavoriteService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = FavoriteRepository(db)
        self.study_packs = StudyPackService(db)

    def list_for_user(self, user_id: uuid.UUID, limit: int, offset: int) -> list[Favorite]:
        return self.repo.list(limit=limit, offset=offset, user_id=user_id)

    def is_favorite(self, user_id: uuid.UUID, study_pack_id: uuid.UUID) -> bool:
        return self.repo.get_for_user_pack(user_id, study_pack_id) is not None

    def add(self, user_id: uuid.UUID, study_pack_id: uuid.UUID) -> Favorite:
        self.study_packs.get_owned(study_pack_id, user_id)  # existence + ownership check
        if self.repo.get_for_user_pack(user_id, study_pack_id):
            raise ConflictError("This study pack is already a favorite")
        return self.repo.create(user_id=user_id, study_pack_id=study_pack_id)

    def toggle(self, user_id: uuid.UUID, study_pack_id: uuid.UUID) -> bool:
        """Returns the new favorite state."""
        self.study_packs.get_owned(study_pack_id, user_id)
        existing = self.repo.get_for_user_pack(user_id, study_pack_id)
        if existing:
            self.repo.delete(existing)
            return False
        self.repo.create(user_id=user_id, study_pack_id=study_pack_id)
        return True

    def remove(self, favorite_id: uuid.UUID, user_id: uuid.UUID) -> None:
        favorite = self.repo.get(favorite_id)
        if favorite is None or favorite.user_id != user_id:
            raise NotFoundError("Favorite")
        self.repo.delete(favorite)
