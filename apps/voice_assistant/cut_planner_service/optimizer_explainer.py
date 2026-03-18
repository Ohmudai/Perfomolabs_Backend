class OptimizerExplainer:
    def explain(self, row: dict) -> str:
        algo = row.get("algorithm_name", "unknown algorithm")
        return f"Current cut plan was generated using {algo} based on fabric width, shade, and shrinkage constraints."
