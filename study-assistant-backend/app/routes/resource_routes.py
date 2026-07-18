import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.controllers import resource_controller
from app.database.session import get_db
from app.middleware.auth import get_current_user
from app.models.user import User
from app.schemas.resource import ResourceCreate, ResourceOut, ResourceUpdate

router = APIRouter(tags=["Resources"])


@router.get("/study-packs/{pack_id}/resources", response_model=list[ResourceOut])
def list_resources(
    pack_id: uuid.UUID,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return resource_controller.list_resources(pack_id, current_user, db, limit, offset)


@router.post("/resources", response_model=ResourceOut, status_code=201)
def create_resource(payload: ResourceCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return resource_controller.create_resource(payload, current_user, db)


@router.put("/resources/{resource_id}", response_model=ResourceOut)
def update_resource(
    resource_id: uuid.UUID,
    payload: ResourceUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return resource_controller.update_resource(resource_id, payload, current_user, db)


@router.delete("/resources/{resource_id}", status_code=204)
def delete_resource(resource_id: uuid.UUID, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    resource_controller.delete_resource(resource_id, current_user, db)
