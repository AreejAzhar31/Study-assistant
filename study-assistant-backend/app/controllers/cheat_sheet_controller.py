import uuid

from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.cheat_sheet import CheatSheetCreate, CheatSheetOut, CheatSheetUpdate
from app.services.cheat_sheet_service import CheatSheetService


def list_cheat_sheets(pack_id: uuid.UUID, user: User, db: Session, limit: int, offset: int) -> list[CheatSheetOut]:
    service = CheatSheetService(db)
    return [CheatSheetOut.model_validate(s) for s in service.list_for_pack(pack_id, user.id, limit, offset)]


def create_cheat_sheet(payload: CheatSheetCreate, user: User, db: Session) -> CheatSheetOut:
    service = CheatSheetService(db)
    section = service.create(user.id, **payload.model_dump())
    return CheatSheetOut.model_validate(section)


def update_cheat_sheet(section_id: uuid.UUID, payload: CheatSheetUpdate, user: User, db: Session) -> CheatSheetOut:
    service = CheatSheetService(db)
    section = service.update(section_id, user.id, **payload.model_dump(exclude_unset=True))
    return CheatSheetOut.model_validate(section)


def delete_cheat_sheet(section_id: uuid.UUID, user: User, db: Session) -> None:
    service = CheatSheetService(db)
    service.delete(section_id, user.id)
