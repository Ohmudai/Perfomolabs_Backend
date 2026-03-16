from __future__ import annotations


class ConfidenceEngine:
    def score(self, intent_confidence: float, records_count: int) -> float:
        base = max(0.0, min(intent_confidence, 1.0))
        if records_count <= 0:
            return round(max(0.35, base - 0.15), 2)
        if records_count < 3:
            return round(min(1.0, base + 0.02), 2)
        return round(min(1.0, base + 0.08), 2)
