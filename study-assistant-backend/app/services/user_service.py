import uuid

from sqlalchemy.orm import Session

from app.models.user import User
from app.repositories.user_repository import UserRepository


class UserService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = UserRepository(db)

    def update_profile(self, user_id: uuid.UUID, **kwargs) -> User:
        user = self.repo.get(user_id)
        return self.repo.update(user, **kwargs)
