import uuid

from sqlalchemy.orm import Session

from app.models.cheat_sheet import CheatSheet
from app.repositories.cheat_sheet_repository import CheatSheetRepository
from app.services.study_pack_service import StudyPackService
from app.utils.exceptions import NotFoundError


class CheatSheetService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = CheatSheetRepository(db)
        self.study_packs = StudyPackService(db)

    def list_for_pack(self, pack_id: uuid.UUID, user_id: uuid.UUID, limit: int, offset: int) -> list[CheatSheet]:
        self.study_packs.get_owned(pack_id, user_id)
        return self.repo.list(limit=limit, offset=offset, study_pack_id=pack_id)

    def get_owned(self, section_id: uuid.UUID, user_id: uuid.UUID) -> CheatSheet:
        section = self.repo.get(section_id)
        if section is None:
            raise NotFoundError("Cheat sheet section")
        self.study_packs.get_owned(section.study_pack_id, user_id)
        return section

    def create(self, user_id: uuid.UUID, study_pack_id: uuid.UUID, **kwargs) -> CheatSheet:
        self.study_packs.get_owned(study_pack_id, user_id)
        return self.repo.create(study_pack_id=study_pack_id, **kwargs)

    def update(self, section_id: uuid.UUID, user_id: uuid.UUID, **kwargs) -> CheatSheet:
        section = self.get_owned(section_id, user_id)
        return self.repo.update(section, **kwargs)

    def delete(self, section_id: uuid.UUID, user_id: uuid.UUID) -> None:
        section = self.get_owned(section_id, user_id)
        self.repo.delete(section)
