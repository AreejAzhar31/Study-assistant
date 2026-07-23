import uuid

from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.search_history import SearchHistoryCreate, SearchHistoryOut
from app.services.search_history_service import SearchHistoryService


def list_search_history(user: User, db: Session, limit: int, offset: int) -> list[SearchHistoryOut]:
    service = SearchHistoryService(db)
    return [SearchHistoryOut.model_validate(h) for h in service.list_for_user(user.id, limit, offset)]


def create_search_history(payload: SearchHistoryCreate, user: User, db: Session) -> SearchHistoryOut:
    service = SearchHistoryService(db)
    entry = service.create(user.id, payload.query)
    return SearchHistoryOut.model_validate(entry)


def delete_search_history(entry_id: uuid.UUID, user: User, db: Session) -> None:
    service = SearchHistoryService(db)
    service.delete(entry_id, user.id)


def clear_search_history(user: User, db: Session) -> None:
    service = SearchHistoryService(db)
    service.clear_for_user(user.id)
