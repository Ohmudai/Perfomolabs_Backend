class RollAllocationAnalyzer:
    def summarize(self, allocations: list[dict]) -> dict:
        allocated_rolls = len(allocations)
        total_qty = sum(float(a.get("allocated_qty", 0) or 0) for a in allocations)
        return {"allocated_rolls": allocated_rolls, "total_allocated_qty": round(total_qty, 3)}
