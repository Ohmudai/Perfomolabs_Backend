class UtilizationEngine:
    def compute(self, marker_rows: list[dict]) -> dict:
        if not marker_rows:
            return {"utilization_pct": 0.0}
        values = [float(r.get("utilization_pct", 0) or 0) for r in marker_rows]
        avg = sum(values) / max(len(values), 1)
        return {"utilization_pct": round(avg, 2)}
