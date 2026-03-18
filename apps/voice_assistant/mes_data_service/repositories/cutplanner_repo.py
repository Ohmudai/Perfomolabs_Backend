from ..db_client import ReadOnlyDBClient


class CutPlannerRepository:
    def __init__(self, db: ReadOnlyDBClient) -> None:
        self.db = db

    def get_roll_allocation(self, cut_order_id: str | None = None) -> list[dict]:
        if cut_order_id:
            return self.db.fetch_all(
                "SELECT * FROM roll_allocation WHERE cut_order_id = :cut_order_id LIMIT 200",
                {"cut_order_id": cut_order_id},
            )
        return self.db.fetch_all("SELECT * FROM roll_allocation ORDER BY created_at DESC LIMIT 200")

    def get_fabric_utilization(self, cut_order_id: str | None = None) -> list[dict]:
        if cut_order_id:
            return self.db.fetch_all(
                "SELECT * FROM marker_results WHERE cut_order_id = :cut_order_id LIMIT 100",
                {"cut_order_id": cut_order_id},
            )
        return self.db.fetch_all("SELECT * FROM marker_results ORDER BY created_at DESC LIMIT 100")

    def get_deviation_summary(self, cut_order_id: str | None = None) -> list[dict]:
        if cut_order_id:
            return self.db.fetch_all(
                "SELECT * FROM deviation_logs WHERE cut_order_id = :cut_order_id LIMIT 100",
                {"cut_order_id": cut_order_id},
            )
        return self.db.fetch_all("SELECT * FROM deviation_logs ORDER BY logged_at DESC LIMIT 100")
