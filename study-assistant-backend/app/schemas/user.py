from uuid import UUID

from pydantic import BaseModel, EmailStr, Field

from app.schemas.common import IDTimestampMixin


class UserBase(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    email: EmailStr


class UserCreate(UserBase):
    password: str = Field(min_length=8, max_length=128)


class UserUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)
    avatar_color: str | None = None


class UserOut(IDTimestampMixin, UserBase):
    avatar_color: str
    plan: str
    study_streak: int
    is_active: bool


class UserSummary(BaseModel):
    """Lightweight user representation embedded in other responses."""

    id: UUID
    name: str
    email: EmailStr

    class Config:
        from_attributes = True
