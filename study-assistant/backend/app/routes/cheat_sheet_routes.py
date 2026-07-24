import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.controllers import cheat_sheet_controller
from app.database.session import get_db
from app.middleware.auth import get_current_user
from app.models.user import User
from app.schemas.cheat_sheet import CheatSheetCreate, CheatSheetOut, CheatSheetUpdate

router = APIRouter(tags=["Cheat Sheets"])


@router.get("/study-packs/{pack_id}/cheat-sheets", response_model=list[CheatSheetOut])
def list_cheat_sheets(
    pack_id: uuid.UUID,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return cheat_sheet_controller.list_cheat_sheets(pack_id, current_user, db, limit, offset)


@router.post("/cheat-sheets", response_model=CheatSheetOut, status_code=201)
def create_cheat_sheet(payload: CheatSheetCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return cheat_sheet_controller.create_cheat_sheet(payload, current_user, db)


@router.put("/cheat-sheets/{section_id}", response_model=CheatSheetOut)
def update_cheat_sheet(
    section_id: uuid.UUID,
    payload: CheatSheetUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return cheat_sheet_controller.update_cheat_sheet(section_id, payload, current_user, db)


@router.delete("/cheat-sheets/{section_id}", status_code=204)
def delete_cheat_sheet(section_id: uuid.UUID, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    cheat_sheet_controller.delete_cheat_sheet(section_id, current_user, db)
