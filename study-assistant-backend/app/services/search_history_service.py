import uuid

from sqlalchemy.orm import Session

from app.models.search_history import SearchHistory
from app.repositories.search_history_repository import SearchHistoryRepository
from app.utils.exceptions import NotFoundError


class SearchHistoryService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = SearchHistoryRepository(db)

    def list_for_user(self, user_id: uuid.UUID, limit: int, offset: int) -> list[SearchHistory]:
        return self.repo.list(limit=limit, offset=offset, user_id=user_id)

    def create(self, user_id: uuid.UUID, query: str) -> SearchHistory:
        return self.repo.create(user_id=user_id, query=query)

    def delete(self, entry_id: uuid.UUID, user_id: uuid.UUID) -> None:
        entry = self.repo.get(entry_id)
        if entry is None or entry.user_id != user_id:
            raise NotFoundError("Search history entry")
        self.repo.delete(entry)

    def clear_for_user(self, user_id: uuid.UUID) -> None:
        for entry in self.repo.list(limit=1000, offset=0, user_id=user_id):
            self.repo.delete(entry)
