class DeviationAnalyzer:
    def summarize(self, rows: list[dict]) -> dict:
        shortage = sum(1 for r in rows if str(r.get("deviation_type", "")).lower() == "shortage")
        excess = sum(1 for r in rows if str(r.get("deviation_type", "")).lower() == "excess")
        split = sum(1 for r in rows if "split" in str(r.get("deviation_type", "")).lower())
        return {"shortage": shortage, "excess": excess, "split": split, "total_deviations": len(rows)}
