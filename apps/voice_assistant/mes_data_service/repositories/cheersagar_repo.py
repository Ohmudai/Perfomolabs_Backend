from ..db_client import ReadOnlyDBClient


class CheerSagarRepository:
    def __init__(self, db: ReadOnlyDBClient) -> None:
        self.db = db

    def get_production_status(self) -> list[dict]:
        # Replace table/view names with actual read-only MES objects.
        return self.db.fetch_all("SELECT * FROM production_dashboard LIMIT 100")

    def get_machine_maintenance(self, machine_id: str | None = None) -> list[dict]:
        if machine_id:
            return self.db.fetch_all(
                "SELECT * FROM maintenance_logs WHERE machine_id = :machine_id ORDER BY service_date DESC LIMIT 50",
                {"machine_id": machine_id},
            )
        return self.db.fetch_all("SELECT * FROM maintenance_logs ORDER BY service_date DESC LIMIT 50")
