from app.models.cheat_sheet import CheatSheet
from app.repositories.base import BaseRepository


class CheatSheetRepository(BaseRepository[CheatSheet]):
    model = CheatSheet
