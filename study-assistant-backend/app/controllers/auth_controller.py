from sqlalchemy.orm import Session

from app.schemas.auth import AuthResponse, LoginRequest, LogoutRequest, RefreshRequest, RegisterRequest, TokenPair
from app.schemas.common import Message
from app.schemas.user import UserOut
from app.services.auth_service import AuthService


def register_user(payload: RegisterRequest, db: Session) -> AuthResponse:
    service = AuthService(db)
    user, tokens = service.register(payload.name, payload.email, payload.password)
    return AuthResponse(user=UserOut.model_validate(user), **tokens.model_dump())


def login_user(payload: LoginRequest, db: Session) -> AuthResponse:
    service = AuthService(db)
    user, tokens = service.login(payload.email, payload.password)
    return AuthResponse(user=UserOut.model_validate(user), **tokens.model_dump())


def refresh_tokens(payload: RefreshRequest, db: Session) -> TokenPair:
    service = AuthService(db)
    return service.refresh(payload.refresh_token)


def logout_user(payload: LogoutRequest, db: Session) -> Message:
    service = AuthService(db)
    service.logout(payload.refresh_token)
    return Message(detail="Logged out successfully")
