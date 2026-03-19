from __future__ import annotations

import re
from dataclasses import dataclass, field


@dataclass
class EntityResult:
    machine_id: str | None = None
    cut_order_id: str | None = None
    style_id: str | None = None
    marker_id: str | None = None
    cbr_no: str | None = None
    extras: dict = field(default_factory=dict)


class EntityExtractor:
    def extract(self, text: str) -> EntityResult:
        q = text or ""

        machine_id = self._first_match(q, r"\b(?:machine\s*)?([CM]\d{1,5})\b")
        cut_order_id = self._first_match(q, r"\b(?:cut\s*order\s*)?([C]\d{2,6})\b")
        style_id = self._first_match(q, r"\b(?:style\s*)?([A-Z]\d{2,6})\b")
        marker_id = self._first_match(q, r"\b(?:marker\s*)?(MK\d{2,6})\b")
        cbr_no = self._first_match(q, r"\b(?:cbr\s*(?:no)?\s*)?(\d{3,6})\b")

        return EntityResult(
            machine_id=machine_id,
            cut_order_id=cut_order_id,
            style_id=style_id,
            marker_id=marker_id,
            cbr_no=cbr_no,
        )

    @staticmethod
    def _first_match(text: str, pattern: str) -> str | None:
        m = re.search(pattern, text, flags=re.IGNORECASE)
        return m.group(1).upper() if m else None
