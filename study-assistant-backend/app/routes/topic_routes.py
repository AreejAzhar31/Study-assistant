import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.controllers import topic_controller
from app.database.session import get_db
from app.middleware.auth import get_current_user
from app.models.user import User
from app.schemas.subject import TopicCreate, TopicOut, TopicUpdate

router = APIRouter(tags=["Topics"])


@router.get("/subjects/{subject_id}/topics", response_model=list[TopicOut])
def list_topics(
    subject_id: uuid.UUID,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return topic_controller.list_topics(subject_id, current_user, db, limit, offset)


@router.post("/topics", response_model=TopicOut, status_code=201)
def create_topic(payload: TopicCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return topic_controller.create_topic(payload, current_user, db)


@router.put("/topics/{topic_id}", response_model=TopicOut)
def update_topic(
    topic_id: uuid.UUID,
    payload: TopicUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return topic_controller.update_topic(topic_id, payload, current_user, db)


@router.delete("/topics/{topic_id}", status_code=204)
def delete_topic(topic_id: uuid.UUID, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    topic_controller.delete_topic(topic_id, current_user, db)
