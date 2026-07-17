from sqlalchemy import select

from app.models.favorite import Favorite
from app.repositories.base import BaseRepository


class FavoriteRepository(BaseRepository[Favorite]):
    model = Favorite

    def get_for_user_pack(self, user_id, study_pack_id) -> Favorite | None:
        stmt = select(Favorite).where(Favorite.user_id == user_id, Favorite.study_pack_id == study_pack_id)
        return self.db.scalars(stmt).first()
