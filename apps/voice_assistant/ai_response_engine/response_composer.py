from __future__ import annotations

from ai_response_engine.response_templates import unknown_reply


class ResponseComposer:
    def compose(self, intent: str, summary: dict, records: list[dict]) -> str:
        if summary.get("answer"):
            return str(summary["answer"])

        if intent == "cutplan_roll_allocation" or intent == "cutplan_marker_rolls":
            return (
                f"Roll allocation fetched: records={summary.get('records', len(records))}, "
                f"allocated rolls={summary.get('allocated_rolls', 0)}, "
                f"total allocated qty={summary.get('total_allocated_qty', 0)}."
            )

        if intent == "cutplan_fabric_required":
            return (
                f"Fabric requirement estimate fetched from planning data: records={summary.get('records', len(records))}, "
                f"total order qty={summary.get('total_order_qty', 0)}."
            )

        if intent == "production_status":
            return (
                "Current production snapshot: "
                f"Today cut={summary.get('today_cut', 0)}, "
                f"sew={summary.get('today_sew', 0)}, "
                f"fin={summary.get('today_fin', 0)}, "
                f"pack={summary.get('today_pack', 0)}."
            )

        if intent == "planning_status":
            return (
                f"Planning status fetched: plan records={summary.get('plan_records', 0)}, "
                f"to-do={summary.get('todo_records', 0)}, pending={summary.get('pending_tasks', 0)}."
            )

        if intent == "cutplan_fabric_utilization":
            return f"Estimated fabric utilization is {summary.get('utilization_pct', 0)}%."

        if intent == "spreading_deviation":
            return (
                f"Spreading deviation status: deviations={summary.get('deviation_records', 0)} "
                f"from total rows={summary.get('total_records', len(records))}."
            )

        if intent == "fabric_shortage_last_batch":
            return (
                f"Shortage check complete: flagged={summary.get('shortage_like_records', 0)} "
                f"out of {summary.get('total_records', len(records))} records."
            )

        if intent == "unknown":
            return unknown_reply()

        return f"Request processed successfully. Records returned: {len(records)}."
