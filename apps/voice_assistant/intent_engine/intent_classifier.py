from __future__ import annotations

from dataclasses import dataclass


@dataclass
class IntentResult:
    intent: str
    confidence: float


class IntentClassifier:
    """Keyword intent classifier tuned for MES planning/cut-planner voice queries."""

    def classify(self, text: str) -> IntentResult:
        q = (text or "").lower()

        # Machine knowledge and diagnostics
        if "sewing machine" in q or "spreading machine" in q or "components" in q:
            return IntentResult("machine_operation_explain", 0.92)
        if "skipping stitch" in q or "skip stitch" in q:
            return IntentResult("machine_issue_diagnosis", 0.92)

        # Maintenance
        if "maintenance status" in q or ("last serviced" in q) or ("serviced" in q and "machine" in q):
            return IntentResult("machine_maintenance_status", 0.9)

        # Planning/cut planner
        if "roll allocation" in q or ("allocated" in q and "roll" in q):
            return IntentResult("cutplan_roll_allocation", 0.93)
        if "fabric required" in q or "how much fabric" in q or "fabric requirement" in q:
            return IntentResult("cutplan_fabric_required", 0.9)
        if "active cut plan" in q or "currently active" in q:
            return IntentResult("cutplan_active_plan", 0.86)
        if "algorithm" in q or "generated" in q and "cut plan" in q:
            return IntentResult("cutplan_algorithm_explain", 0.9)
        if "marker" in q and "roll" in q:
            return IntentResult("cutplan_marker_rolls", 0.9)
        if "leftover" in q or "remnant" in q or "end bits" in q:
            return IntentResult("cutplan_leftover_fabric", 0.89)
        if "reduce fabric waste" in q or "fabric waste" in q:
            return IntentResult("cutplan_waste_reduction", 0.88)
        if "fabric utilization" in q or "utilization" in q:
            return IntentResult("cutplan_fabric_utilization", 0.9)

        # Production and deviations
        if "cutting status" in q or "current production" in q or "today production" in q:
            return IntentResult("production_status", 0.88)
        if "deviation" in q and "spreading" in q:
            return IntentResult("spreading_deviation", 0.9)
        if "fabric shortage" in q or "shortage" in q:
            return IntentResult("fabric_shortage_last_batch", 0.85)

        # Broad planning fallback
        if "plan" in q or "planning" in q or "pending" in q:
            return IntentResult("planning_status", 0.78)

        return IntentResult("unknown", 0.4)
