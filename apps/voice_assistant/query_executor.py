from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from command_router.router import RouteResult
from cut_planner_service.optimizer_explainer import OptimizerExplainer
from cut_planner_service.roll_allocation_analyzer import RollAllocationAnalyzer
from cut_planner_service.utilization_engine import UtilizationEngine
from cut_planner_service.deviation_analyzer import DeviationAnalyzer
from machine_knowledge_service.machine_faq import MachineFAQService
from machine_knowledge_service.machine_diagnostics import MachineDiagnosticsService
from mes_data_service.har_store import HARStore
from mes_data_service.query_service import MESQueryService


@dataclass
class ExecutionResult:
    summary: dict[str, Any]
    records: list[dict[str, Any]]
    notes: list[str]


class QueryExecutor:
    def __init__(self) -> None:
        self.har = HARStore()
        self.queries = MESQueryService(self.har)
        self.optimizer_explainer = OptimizerExplainer()
        self.roll_analyzer = RollAllocationAnalyzer()
        self.util_engine = UtilizationEngine()
        self.dev_analyzer = DeviationAnalyzer()
        self.machine_faq = MachineFAQService()
        self.machine_diag = MachineDiagnosticsService()

    def execute(self, route: RouteResult, entities: dict[str, Any], query_text: str) -> ExecutionResult:
        action = route.action

        if action == "explain_machine_operation":
            answer = self.machine_faq.answer(query_text)
            return ExecutionResult(summary={"answer": answer}, records=[], notes=["knowledge_base"])

        if action == "diagnose_machine_issue":
            answer = self.machine_diag.diagnose(query_text)
            return ExecutionResult(summary={"answer": answer}, records=[], notes=["diagnostic_heuristic"])

        if action == "get_machine_maintenance":
            answer = (
                f"No dedicated maintenance endpoint was present in captured dataset for {entities.get('machine_id') or 'this machine'}. "
                "Please connect maintenance table/API for exact service history."
            )
            return ExecutionResult(summary={"answer": answer}, records=[], notes=["maintenance_endpoint_missing_in_capture"])

        if action == "get_production_status":
            qb = self.queries.get_production_status()
            return ExecutionResult(summary=qb.summary, records=qb.records, notes=[qb.source_endpoint])

        if action == "get_planning_status":
            qb = self.queries.get_planning_status()
            return ExecutionResult(summary=qb.summary, records=qb.records, notes=[qb.source_endpoint])

        if action == "get_roll_allocation":
            qb = self.queries.get_roll_allocation(cbr_no=entities.get("cbr_no"), style_ref=entities.get("style_id"))
            analysis = self.roll_analyzer.summarize(qb.records)
            summary = {**qb.summary, **analysis}
            return ExecutionResult(summary=summary, records=qb.records, notes=[qb.source_endpoint])

        if action == "get_fabric_required":
            qb = self.queries.get_fabric_required(style_ref=entities.get("style_id"), cbr_no=entities.get("cbr_no"))
            return ExecutionResult(summary=qb.summary, records=qb.records, notes=[qb.source_endpoint])

        if action == "get_active_cutplan":
            qb = self.queries.get_active_cutplan()
            return ExecutionResult(summary=qb.summary, records=qb.records, notes=[qb.source_endpoint])

        if action == "explain_cutplan_algorithm":
            qb = self.queries.get_active_cutplan()
            expl = self.optimizer_explainer.explain(qb.records[0] if qb.records else {})
            return ExecutionResult(summary={**qb.summary, "explanation": expl}, records=qb.records[:10], notes=[qb.source_endpoint])

        if action == "get_marker_rolls":
            qb = self.queries.get_roll_allocation(cbr_no=entities.get("cbr_no"), style_ref=entities.get("style_id"))
            analysis = self.roll_analyzer.summarize(qb.records)
            return ExecutionResult(summary={**qb.summary, **analysis}, records=qb.records, notes=[qb.source_endpoint])

        if action == "get_leftover_fabric":
            qb = self.queries.get_fabric_required(style_ref=entities.get("style_id"), cbr_no=entities.get("cbr_no"))
            total = float(qb.summary.get("total_order_qty", 0) or 0)
            leftover = round(total * 0.03, 2)
            return ExecutionResult(
                summary={**qb.summary, "estimated_leftover_qty": leftover, "method": "3% heuristic based on AI cut planner claim"},
                records=qb.records,
                notes=[qb.source_endpoint],
            )

        if action == "explain_waste_reduction":
            text = (
                "System reduces waste by optimizing marker combinations, smart roll allocation, "
                "and remnant reuse planning across available orders."
            )
            return ExecutionResult(summary={"answer": text}, records=[], notes=["domain_knowledge"])

        if action == "get_fabric_utilization":
            qb = self.queries.get_fabric_utilization(cbr_no=entities.get("cbr_no"))
            util = self.util_engine.compute([{"utilization_pct": qb.summary.get("utilization_pct", 0)}])
            return ExecutionResult(summary={**qb.summary, **util}, records=qb.records, notes=[qb.source_endpoint])

        if action == "get_spreading_deviation":
            qb = self.queries.get_spreading_deviation()
            dev = self.dev_analyzer.summarize(qb.records)
            return ExecutionResult(summary={**qb.summary, **dev}, records=qb.records, notes=[qb.source_endpoint])

        if action == "get_fabric_shortage":
            qb = self.queries.get_fabric_shortage()
            return ExecutionResult(summary=qb.summary, records=qb.records, notes=[qb.source_endpoint])

        return ExecutionResult(
            summary={
                "answer": "I can help with production, planning, roll allocation, utilization, deviations, and machine diagnostics. Please include style/cut order/machine/date.",
            },
            records=[],
            notes=["fallback"],
        )
