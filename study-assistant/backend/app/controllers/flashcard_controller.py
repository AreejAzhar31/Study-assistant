import uuid

from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.flashcard import FlashcardCreate, FlashcardOut, FlashcardUpdate
from app.services.flashcard_service import FlashcardService


def list_flashcards(pack_id: uuid.UUID, user: User, db: Session, limit: int, offset: int) -> list[FlashcardOut]:
    service = FlashcardService(db)
    return [FlashcardOut.model_validate(c) for c in service.list_for_pack(pack_id, user.id, limit, offset)]


def create_flashcard(payload: FlashcardCreate, user: User, db: Session) -> FlashcardOut:
    service = FlashcardService(db)
    card = service.create(user.id, **payload.model_dump())
    return FlashcardOut.model_validate(card)


def update_flashcard(flashcard_id: uuid.UUID, payload: FlashcardUpdate, user: User, db: Session) -> FlashcardOut:
    service = FlashcardService(db)
    card = service.update(flashcard_id, user.id, **payload.model_dump(exclude_unset=True))
    return FlashcardOut.model_validate(card)


def delete_flashcard(flashcard_id: uuid.UUID, user: User, db: Session) -> None:
    service = FlashcardService(db)
    service.delete(flashcard_id, user.id)
