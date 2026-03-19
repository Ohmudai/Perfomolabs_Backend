from __future__ import annotations

from dataclasses import dataclass


@dataclass
class RouteResult:
    source: str
    action: str


class CommandRouter:
    _MAP: dict[str, RouteResult] = {
        "machine_operation_explain": RouteResult("machine_knowledge", "explain_machine_operation"),
        "machine_issue_diagnosis": RouteResult("machine_knowledge", "diagnose_machine_issue"),
        "machine_maintenance_status": RouteResult("cheersagar", "get_machine_maintenance"),
        "planning_status": RouteResult("planning", "get_planning_status"),
        "production_status": RouteResult("reports", "get_production_status"),
        "cutplan_roll_allocation": RouteResult("cutplanner", "get_roll_allocation"),
        "cutplan_fabric_required": RouteResult("cutplanner", "get_fabric_required"),
        "cutplan_active_plan": RouteResult("cutplanner", "get_active_cutplan"),
        "cutplan_algorithm_explain": RouteResult("cutplanner", "explain_cutplan_algorithm"),
        "cutplan_marker_rolls": RouteResult("cutplanner", "get_marker_rolls"),
        "cutplan_leftover_fabric": RouteResult("cutplanner", "get_leftover_fabric"),
        "cutplan_waste_reduction": RouteResult("cutplanner", "explain_waste_reduction"),
        "cutplan_fabric_utilization": RouteResult("cutplanner", "get_fabric_utilization"),
        "spreading_deviation": RouteResult("reports", "get_spreading_deviation"),
        "fabric_shortage_last_batch": RouteResult("reports", "get_fabric_shortage"),
        "unknown": RouteResult("ai", "fallback"),
    }

    def route(self, intent: str) -> RouteResult:
        return self._MAP.get(intent, self._MAP["unknown"])
