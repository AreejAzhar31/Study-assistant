import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.controllers import flashcard_controller
from app.database.session import get_db
from app.middleware.auth import get_current_user
from app.models.user import User
from app.schemas.flashcard import FlashcardCreate, FlashcardOut, FlashcardUpdate

router = APIRouter(tags=["Flashcards"])


@router.get("/study-packs/{pack_id}/flashcards", response_model=list[FlashcardOut])
def list_flashcards(
    pack_id: uuid.UUID,
    limit: int = Query(100, ge=1, le=300),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return flashcard_controller.list_flashcards(pack_id, current_user, db, limit, offset)


@router.post("/flashcards", response_model=FlashcardOut, status_code=201)
def create_flashcard(payload: FlashcardCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return flashcard_controller.create_flashcard(payload, current_user, db)


@router.put("/flashcards/{flashcard_id}", response_model=FlashcardOut)
def update_flashcard(
    flashcard_id: uuid.UUID,
    payload: FlashcardUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return flashcard_controller.update_flashcard(flashcard_id, payload, current_user, db)


@router.delete("/flashcards/{flashcard_id}", status_code=204)
def delete_flashcard(flashcard_id: uuid.UUID, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    flashcard_controller.delete_flashcard(flashcard_id, current_user, db)
