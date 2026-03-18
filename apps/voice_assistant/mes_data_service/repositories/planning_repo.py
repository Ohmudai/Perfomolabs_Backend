from ..db_client import ReadOnlyDBClient


class PlanningRepository:
    def __init__(self, db: ReadOnlyDBClient) -> None:
        self.db = db

    def get_planning_status(self) -> list[dict]:
        return self.db.fetch_all("SELECT * FROM plan_entries ORDER BY created_at DESC LIMIT 100")
