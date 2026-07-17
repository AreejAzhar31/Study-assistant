from datetime import datetime, timezone

from jose import JWTError
from sqlalchemy.orm import Session

from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.models.user import User
from app.repositories.refresh_token_repository import RefreshTokenRepository
from app.repositories.user_repository import UserRepository
from app.schemas.auth import TokenPair
from app.utils.exceptions import ConflictError, UnauthorizedError


class AuthService:
    def __init__(self, db: Session):
        self.db = db
        self.users = UserRepository(db)
        self.refresh_tokens = RefreshTokenRepository(db)

    def register(self, name: str, email: str, password: str) -> tuple[User, TokenPair]:
        email = email.lower()
        if self.users.get_by_email(email):
            raise ConflictError("An account with this email already exists")

        user = self.users.create(name=name, email=email, hashed_password=hash_password(password))
        tokens = self._issue_tokens(user)
        return user, tokens

    def login(self, email: str, password: str) -> tuple[User, TokenPair]:
        user = self.users.get_by_email(email)
        if user is None or not verify_password(password, user.hashed_password):
            raise UnauthorizedError("Incorrect email or password")
        if not user.is_active:
            raise UnauthorizedError("This account has been deactivated")

        tokens = self._issue_tokens(user)
        return user, tokens

    def refresh(self, refresh_token: str) -> TokenPair:
        try:
            payload = decode_token(refresh_token)
        except JWTError:
            raise UnauthorizedError("Invalid or expired refresh token")

        if payload.get("type") != "refresh":
            raise UnauthorizedError("Expected a refresh token")

        stored = self.refresh_tokens.get_by_jti(payload["jti"])
        if stored is None or stored.revoked:
            raise UnauthorizedError("Refresh token has been revoked")
        if stored.expires_at.replace(tzinfo=timezone.utc) < datetime.now(timezone.utc):
            raise UnauthorizedError("Refresh token has expired")

        user = self.users.get(stored.user_id)
        if user is None or not user.is_active:
            raise UnauthorizedError("User not found or inactive")

        # Rotate: revoke the old refresh token and issue a new pair.
        self.refresh_tokens.revoke(stored)
        return self._issue_tokens(user)

    def logout(self, refresh_token: str) -> None:
        try:
            payload = decode_token(refresh_token)
        except JWTError:
            return  # already invalid; logout is idempotent
        stored = self.refresh_tokens.get_by_jti(payload.get("jti", ""))
        if stored is not None:
            self.refresh_tokens.revoke(stored)

    def _issue_tokens(self, user: User) -> TokenPair:
        access_token, _, _ = create_access_token(str(user.id))
        refresh_token, jti, expires_at = create_refresh_token(str(user.id))
        self.refresh_tokens.create(user_id=user.id, jti=jti, expires_at=expires_at)
        return TokenPair(access_token=access_token, refresh_token=refresh_token)
