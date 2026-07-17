from sqlalchemy import select

from app.models.progress import Progress
from app.repositories.base import BaseRepository


class ProgressRepository(BaseRepository[Progress]):
    model = Progress

    def get_for_user_pack(self, user_id, study_pack_id) -> Progress | None:
        stmt = select(Progress).where(Progress.user_id == user_id, Progress.study_pack_id == study_pack_id)
        return self.db.scalars(stmt).first()
