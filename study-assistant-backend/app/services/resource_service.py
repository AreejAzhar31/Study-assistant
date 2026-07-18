import uuid

from sqlalchemy.orm import Session

from app.models.resource import Resource
from app.repositories.resource_repository import ResourceRepository
from app.services.study_pack_service import StudyPackService
from app.utils.exceptions import NotFoundError


class ResourceService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = ResourceRepository(db)
        self.study_packs = StudyPackService(db)

    def list_for_pack(self, pack_id: uuid.UUID, user_id: uuid.UUID, limit: int, offset: int) -> list[Resource]:
        self.study_packs.get_owned(pack_id, user_id)
        return self.repo.list(limit=limit, offset=offset, study_pack_id=pack_id)

    def get_owned(self, resource_id: uuid.UUID, user_id: uuid.UUID) -> Resource:
        resource = self.repo.get(resource_id)
        if resource is None:
            raise NotFoundError("Resource")
        self.study_packs.get_owned(resource.study_pack_id, user_id)
        return resource

    def create(self, user_id: uuid.UUID, study_pack_id: uuid.UUID, **kwargs) -> Resource:
        self.study_packs.get_owned(study_pack_id, user_id)
        return self.repo.create(study_pack_id=study_pack_id, **kwargs)

    def update(self, resource_id: uuid.UUID, user_id: uuid.UUID, **kwargs) -> Resource:
        resource = self.get_owned(resource_id, user_id)
        return self.repo.update(resource, **kwargs)

    def delete(self, resource_id: uuid.UUID, user_id: uuid.UUID) -> None:
        resource = self.get_owned(resource_id, user_id)
        self.repo.delete(resource)
