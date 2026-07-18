from app.models.subject import Topic
from app.repositories.base import BaseRepository


class TopicRepository(BaseRepository[Topic]):
    model = Topic
