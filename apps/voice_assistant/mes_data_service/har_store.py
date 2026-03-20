from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from utils.config import CONFIG
from utils.logger import get_logger


logger = get_logger(__name__)


class HARStore:
    """Read-only loader over extracted HAR JSON requests/responses."""

    def __init__(self, path: str | None = None) -> None:
        self.path = Path(path or CONFIG.har_json_path)
        self.entries: list[dict[str, Any]] = []
        self._loaded = False

    def load(self) -> None:
        if self._loaded:
            return
        if not self.path.exists():
            logger.warning("HAR extracted JSON not found: %s", self.path)
            self.entries = []
            self._loaded = True
            return
        with self.path.open("r", encoding="utf-8") as f:
            self.entries = json.load(f)
        self._loaded = True
        logger.info("HARStore loaded %s entries from %s", len(self.entries), self.path)

    def health(self) -> dict[str, Any]:
        self.load()
        return {
            "loaded": self._loaded,
            "path": str(self.path),
            "entries": len(self.entries),
        }

    def find_entries(self, endpoint_contains: str) -> list[dict[str, Any]]:
        self.load()
        key = endpoint_contains.lower()
        return [e for e in self.entries if key in str(e.get("url", "")).lower()]

    def get_response_json(self, endpoint_contains: str) -> dict[str, Any] | list[Any] | None:
        candidates = self.find_entries(endpoint_contains)
        for e in candidates:
            raw = e.get("response_text")
            if not isinstance(raw, str) or not raw.strip():
                continue
            try:
                return json.loads(raw)
            except Exception:
                continue
        return None

    def get_result_rows(
        self,
        endpoint_contains: str,
        list_key: str | None = None,
    ) -> list[dict[str, Any]]:
        payload = self.get_response_json(endpoint_contains)
        if payload is None:
            return []

        result = payload.get("result") if isinstance(payload, dict) else payload

        if isinstance(result, list):
            return [r for r in result if isinstance(r, dict)]

        if isinstance(result, dict):
            if list_key and isinstance(result.get(list_key), list):
                return [r for r in result[list_key] if isinstance(r, dict)]

            # Auto-detect first list in result
            for value in result.values():
                if isinstance(value, list):
                    return [r for r in value if isinstance(r, dict)]

        return []
