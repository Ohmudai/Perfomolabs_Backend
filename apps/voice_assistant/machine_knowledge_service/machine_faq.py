class MachineFAQService:
    _FAQ = {
        "sewing": "Sewing machine operation includes needle feed, thread tension balance, and periodic lubrication.",
        "spreading": "Spreading machine includes roll stand, edge guide, ply counter, and tension control.",
        "skipping": "Skipped stitches are commonly caused by damaged needle, timing mismatch, or thread quality.",
    }

    def answer(self, question: str) -> str:
        q = (question or "").lower()
        for key, value in self._FAQ.items():
            if key in q:
                return value
        return "Machine knowledge is available, but I need a more specific machine question."
