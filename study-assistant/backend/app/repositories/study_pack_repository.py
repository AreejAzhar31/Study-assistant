from app.models.study_pack import StudyPack
from app.repositories.base import BaseRepository


class StudyPackRepository(BaseRepository[StudyPack]):
    model = StudyPack
