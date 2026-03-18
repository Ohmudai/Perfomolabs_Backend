from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from mes_data_service.har_store import HARStore


@dataclass
class QueryBundle:
    summary: dict[str, Any]
    records: list[dict[str, Any]]
    source_endpoint: str


class MESQueryService:
    """Read-only query facade currently backed by HAR captures."""

    def __init__(self, har_store: HARStore | None = None) -> None:
        self.har = har_store or HARStore()

    def get_production_status(self) -> QueryBundle:
        dpr_rows = self.har.get_result_rows("reports/getDPRData", list_key="sendData")
        if dpr_rows:
            row = dpr_rows[0]
            summary = {
                "today_cut": row.get("today_cut", 0),
                "today_sew": row.get("today_sew", 0),
                "today_fin": row.get("today_fin", 0),
                "today_pack": row.get("today_pack", 0),
                "cut_balance": row.get("cut_bal", 0),
                "sew_balance": row.get("sew_bal", 0),
            }
            return QueryBundle(summary=summary, records=dpr_rows, source_endpoint="reports/getDPRData")

        rows = self.har.get_result_rows("reports/getProductionSummaryData", list_key="sendData")
        return QueryBundle(summary={"records": len(rows)}, records=rows, source_endpoint="reports/getProductionSummaryData")

    def get_planning_status(self) -> QueryBundle:
        plan_rows = self.har.get_result_rows("capacity/listPlanEntry", list_key="data")
        todo_rows = self.har.get_result_rows("planning_dashboard/getToDoListData", list_key="data")

        pending = sum(1 for r in todo_rows if str(r.get("status", "")).lower() == "pending")
        today = sum(1 for r in todo_rows if str(r.get("status", "")).lower() == "today")

        summary = {
            "plan_records": len(plan_rows),
            "todo_records": len(todo_rows),
            "today_tasks": today,
            "pending_tasks": pending,
        }
        merged = (plan_rows[:20] + todo_rows[:20])
        return QueryBundle(summary=summary, records=merged, source_endpoint="capacity/listPlanEntry + planning_dashboard/getToDoListData")

    def get_roll_allocation(self, cbr_no: str | None = None, style_ref: str | None = None) -> QueryBundle:
        rows = self.har.get_result_rows("capacity/listPoAllocate", list_key="data")
        if not rows:
            rows = self.har.get_result_rows("capacity/listCbrEntry", list_key="data")

        filtered = self._filter_by_refs(rows, cbr_no=cbr_no, style_ref=style_ref)
        records = filtered or rows
        summary = {
            "records": len(records),
            "cbr_filter": cbr_no,
            "style_filter": style_ref,
            "allocation_type": records[0].get("allocate_type") if records else None,
        }
        return QueryBundle(summary=summary, records=records[:50], source_endpoint="capacity/listPoAllocate")

    def get_fabric_required(self, style_ref: str | None = None, cbr_no: str | None = None) -> QueryBundle:
        rows = self.har.get_result_rows("capacity/listCbrEntry", list_key="data")
        filtered = self._filter_by_refs(rows, cbr_no=cbr_no, style_ref=style_ref)
        records = filtered or rows

        total_order_qty = 0.0
        for r in records:
            total_order_qty += self._to_float(r.get("order_qty"))

        summary = {
            "records": len(records),
            "total_order_qty": round(total_order_qty, 2),
            "note": "Fabric required approximated from order quantities in captured planning data.",
        }
        return QueryBundle(summary=summary, records=records[:50], source_endpoint="capacity/listCbrEntry")

    def get_active_cutplan(self) -> QueryBundle:
        rows = self.har.get_result_rows("capacity/listPlanEntry", list_key="data")
        # Active heuristic: plan_revised == 0 and pre_prod_cmplted == 0
        active = [
            r for r in rows
            if str(r.get("plan_revised", "0")) in {"0", ""} and str(r.get("pre_prod_cmplted", "0")) in {"0", ""}
        ]
        records = active or rows
        summary = {"active_like_records": len(active), "returned_records": len(records)}
        return QueryBundle(summary=summary, records=records[:50], source_endpoint="capacity/listPlanEntry")

    def get_fabric_utilization(self, cbr_no: str | None = None) -> QueryBundle:
        rows = self.har.get_result_rows("reports/getProductionSummaryData", list_key="sendData")
        filtered = self._filter_by_refs(rows, cbr_no=cbr_no, style_ref=None)
        records = filtered or rows

        completed = sum(1 for r in records if str(r.get("completed", "0")) == "1")
        total = max(len(records), 1)
        utilization_pct = round((completed / total) * 100, 2)

        summary = {
            "utilization_pct": utilization_pct,
            "completed_count": completed,
            "total_count": len(records),
            "note": "Utilization derived from completion ratio in captured production summary.",
        }
        return QueryBundle(summary=summary, records=records[:100], source_endpoint="reports/getProductionSummaryData")

    def get_spreading_deviation(self) -> QueryBundle:
        rows = self.har.get_result_rows("planning_dashboard/getToDoListData", list_key="data")
        deviation_rows = [r for r in rows if self._to_float(r.get("deviation")) > 0 or self._to_float(r.get("total_deviation")) > 0]

        summary = {
            "deviation_records": len(deviation_rows),
            "total_records": len(rows),
        }
        return QueryBundle(summary=summary, records=(deviation_rows or rows)[:50], source_endpoint="planning_dashboard/getToDoListData")

    def get_fabric_shortage(self) -> QueryBundle:
        rows = self.har.get_result_rows("reports/getTandAPlanPendingReportData", list_key="sendData")
        shortage_like = [r for r in rows if "short" in str(r).lower() or "bal" in str(r).lower()]
        summary = {
            "shortage_like_records": len(shortage_like),
            "total_records": len(rows),
        }
        return QueryBundle(summary=summary, records=(shortage_like or rows)[:50], source_endpoint="reports/getTandAPlanPendingReportData")

    @staticmethod
    def _to_float(value: Any) -> float:
        if value is None:
            return 0.0
        if isinstance(value, (int, float)):
            return float(value)
        s = str(value).replace(",", "").strip()
        try:
            return float(s)
        except ValueError:
            return 0.0

    def _filter_by_refs(
        self,
        rows: list[dict[str, Any]],
        cbr_no: str | None,
        style_ref: str | None,
    ) -> list[dict[str, Any]]:
        filtered = rows
        if cbr_no:
            filtered = [r for r in filtered if cbr_no in str(r.get("cbr_no", ""))]
        if style_ref:
            target = style_ref.upper()
            filtered = [
                r for r in filtered
                if target in str(r.get("buyer_style_no", "")).upper()
                or target in str(r.get("style", "")).upper()
                or target in str(r.get("style_id", "")).upper()
            ]
        return filtered
