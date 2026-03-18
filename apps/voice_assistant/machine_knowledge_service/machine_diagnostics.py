class MachineDiagnosticsService:
    def diagnose(self, symptoms: str) -> str:
        s = (symptoms or "").lower()
        if "skip" in s and "stitch" in s:
            return "Check needle condition, hook timing, and thread tension settings."
        return "Please provide machine ID and issue details for a precise diagnosis."
