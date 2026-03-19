from __future__ import annotations


class VADService:
    """Simple silence gate for auto-stop style UX."""

    def should_stop(self, silence_seconds: float) -> bool:
        return silence_seconds >= 2.5
