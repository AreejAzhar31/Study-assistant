import uuid

from sqlalchemy.orm import Session

from app.models.flashcard import Flashcard
from app.repositories.flashcard_repository import FlashcardRepository
from app.services.study_pack_service import StudyPackService
from app.utils.exceptions import NotFoundError


class FlashcardService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = FlashcardRepository(db)
        self.study_packs = StudyPackService(db)

    def list_for_pack(self, pack_id: uuid.UUID, user_id: uuid.UUID, limit: int, offset: int) -> list[Flashcard]:
        self.study_packs.get_owned(pack_id, user_id)
        return self.repo.list(limit=limit, offset=offset, study_pack_id=pack_id)

    def get_owned(self, flashcard_id: uuid.UUID, user_id: uuid.UUID) -> Flashcard:
        card = self.repo.get(flashcard_id)
        if card is None:
            raise NotFoundError("Flashcard")
        self.study_packs.get_owned(card.study_pack_id, user_id)
        return card

    def create(self, user_id: uuid.UUID, study_pack_id: uuid.UUID, **kwargs) -> Flashcard:
        self.study_packs.get_owned(study_pack_id, user_id)
        return self.repo.create(study_pack_id=study_pack_id, **kwargs)

    def update(self, flashcard_id: uuid.UUID, user_id: uuid.UUID, **kwargs) -> Flashcard:
        card = self.get_owned(flashcard_id, user_id)
        for key, value in kwargs.items():
            if value is not None:
                setattr(card, key, value)
        self.db.commit()
        self.db.refresh(card)
        return card

    def delete(self, flashcard_id: uuid.UUID, user_id: uuid.UUID) -> None:
        card = self.get_owned(flashcard_id, user_id)
        self.repo.delete(card)
