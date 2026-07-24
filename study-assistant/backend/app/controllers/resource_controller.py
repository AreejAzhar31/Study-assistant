import uuid

from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.resource import ResourceCreate, ResourceOut, ResourceUpdate
from app.services.resource_service import ResourceService


def list_resources(pack_id: uuid.UUID, user: User, db: Session, limit: int, offset: int) -> list[ResourceOut]:
    service = ResourceService(db)
    return [ResourceOut.model_validate(r) for r in service.list_for_pack(pack_id, user.id, limit, offset)]


def create_resource(payload: ResourceCreate, user: User, db: Session) -> ResourceOut:
    service = ResourceService(db)
    resource = service.create(user.id, **payload.model_dump())
    return ResourceOut.model_validate(resource)


def update_resource(resource_id: uuid.UUID, payload: ResourceUpdate, user: User, db: Session) -> ResourceOut:
    service = ResourceService(db)
    resource = service.update(resource_id, user.id, **payload.model_dump(exclude_unset=True))
    return ResourceOut.model_validate(resource)


def delete_resource(resource_id: uuid.UUID, user: User, db: Session) -> None:
    service = ResourceService(db)
    service.delete(resource_id, user.id)
