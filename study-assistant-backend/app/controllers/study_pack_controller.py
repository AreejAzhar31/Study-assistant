import uuid

from sqlalchemy.orm import Session

from app.models.study_pack import StudyPack
from app.models.user import User
from app.schemas.study_pack import StudyPackCreate, StudyPackOut, StudyPackUpdate
from app.services.favorite_service import FavoriteService
from app.services.study_pack_service import StudyPackService


def _to_out(pack: StudyPack, is_favorite: bool) -> StudyPackOut:
    return StudyPackOut(
        id=pack.id,
        created_at=pack.created_at,
        updated_at=pack.updated_at,
        user_id=pack.user_id,
        subject_id=pack.subject_id,
        title=pack.title,
        progress=pack.progress,
        topics=[t.name for t in pack.topics],
        is_favorite=is_favorite,
    )


def list_study_packs(user: User, db: Session, limit: int, offset: int, subject_id: uuid.UUID | None) -> list[StudyPackOut]:
    packs_service = StudyPackService(db)
    favorites_service = FavoriteService(db)
    packs = packs_service.list_for_user(user.id, limit, offset, subject_id)
    return [_to_out(p, favorites_service.is_favorite(user.id, p.id)) for p in packs]


def get_study_pack(pack_id: uuid.UUID, user: User, db: Session) -> StudyPackOut:
    packs_service = StudyPackService(db)
    favorites_service = FavoriteService(db)
    pack = packs_service.get_owned(pack_id, user.id)
    return _to_out(pack, favorites_service.is_favorite(user.id, pack.id))


def create_study_pack(payload: StudyPackCreate, user: User, db: Session) -> StudyPackOut:
    service = StudyPackService(db)
    pack = service.create(user.id, payload.title, payload.subject_id, payload.topic_ids)
    return _to_out(pack, False)


def update_study_pack(pack_id: uuid.UUID, payload: StudyPackUpdate, user: User, db: Session) -> StudyPackOut:
    service = StudyPackService(db)
    favorites_service = FavoriteService(db)
    pack = service.update(pack_id, user.id, **payload.model_dump(exclude_unset=True))
    return _to_out(pack, favorites_service.is_favorite(user.id, pack.id))


def delete_study_pack(pack_id: uuid.UUID, user: User, db: Session) -> None:
    service = StudyPackService(db)
    service.delete(pack_id, user.id)
