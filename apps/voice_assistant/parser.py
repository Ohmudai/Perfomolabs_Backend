from __future__ import annotations

from dataclasses import dataclass, field
import re
from typing import Any

from apps.voice_assistant.intent_mapper import required_entities_for_intent


_SPACE_RE = re.compile(r"\s+")


@dataclass
class ParseResult:
    ok: bool
    intent: str | None
    entities: dict[str, Any] = field(default_factory=dict)
    attributes: dict[str, Any] = field(default_factory=dict)
    confidence: float = 0.0
    errors: list[dict[str, str]] = field(default_factory=list)


class VoiceCommandParser:
    """
    Converts natural-language command text into structured intent+entities.
    Rules are deterministic to avoid implicit assumptions.
    """

    _intent_patterns: dict[str, tuple[str, ...]] = {
        "putaway": (
            r"\bputaway\b",
            r"\bput\b",
            r"\bmaterial\b",
            r"\bgr\b",
            r"\bbin\b",
        ),
        "create_user": (
            r"\bcreate\b.*\buser\b",
            r"\badd\b.*\buser\b",
            r"\bnew\b.*\buser\b",
            r"\bentry\b.*\buser\b",
            r"\brole\b",
        ),
        "update_inventory": (
            r"\bupdate\b.*\binventory\b",
            r"\binventory\b",
            r"\bquantity\b",
            r"\bqty\b",
            r"\bitem\b",
        ),
    }

    def parse(self, raw_text: str | None) -> ParseResult:
        text = (raw_text or "").strip()
        if not text:
            return ParseResult(
                ok=False,
                intent=None,
                errors=[{"field": "voice_text", "code": "empty_input", "message": "Input text is required"}],
            )

        normalized = _SPACE_RE.sub(" ", text)
        intent, score, tie = self._infer_intent(normalized)
        if tie:
            return ParseResult(
                ok=False,
                intent=None,
                errors=[
                    {
                        "field": "intent",
                        "code": "ambiguous_intent",
                        "message": "Intent is ambiguous. Please rephrase with one clear action.",
                    }
                ],
            )
        if not intent:
            return ParseResult(
                ok=False,
                intent=None,
                errors=[
                    {
                        "field": "intent",
                        "code": "intent_not_detected",
                        "message": "Unable to detect intent from input.",
                    }
                ],
            )

        entities = self._extract_entities(normalized)
        missing = [field for field in required_entities_for_intent(intent) if not self._has_value(entities.get(field))]
        if missing:
            return ParseResult(
                ok=False,
                intent=intent,
                entities=entities,
                confidence=self._confidence(score),
                errors=[
                    {
                        "field": ",".join(missing),
                        "code": "missing_required_entities",
                        "message": f"Missing required fields for intent '{intent}': {', '.join(missing)}",
                    }
                ],
            )

        return ParseResult(
            ok=True,
            intent=intent,
            entities=entities,
            attributes={"raw_text": normalized},
            confidence=self._confidence(score),
        )

    def _infer_intent(self, text: str) -> tuple[str | None, int, bool]:
        scores: dict[str, int] = {}
        for intent, patterns in self._intent_patterns.items():
            scores[intent] = sum(1 for p in patterns if re.search(p, text, flags=re.IGNORECASE))

        best_intent = None
        best_score = 0
        tie = False
        for intent, score in scores.items():
            if score > best_score:
                best_intent = intent
                best_score = score
                tie = False
            elif score > 0 and score == best_score:
                tie = True

        if best_score == 0:
            return None, 0, False
        return best_intent, best_score, tie

    def _extract_entities(self, text: str) -> dict[str, Any]:
        entities: dict[str, Any] = {}

        gr_match = re.search(r"\bgr[\s:#-]*([0-9]{4,})\b", text, flags=re.IGNORECASE)
        if gr_match:
            entities["gr_number"] = gr_match.group(1)

        bin_match = re.search(r"\bbin[\s:#-]*([A-Za-z0-9_-]+)\b", text, flags=re.IGNORECASE)
        if bin_match:
            entities["bin"] = bin_match.group(1).upper()

        user_match = re.search(r"\buser\s+([A-Za-z][A-Za-z0-9 .'-]{1,80}?)(?=\s+with\b|\s+role\b|$)", text, flags=re.IGNORECASE)
        if user_match:
            entities["user_name"] = _SPACE_RE.sub(" ", user_match.group(1)).strip()

        role_match = re.search(r"\brole\s+([A-Za-z_][A-Za-z0-9_-]{1,40})\b", text, flags=re.IGNORECASE)
        if role_match:
            entities["role"] = role_match.group(1).upper()

        email_match = re.search(r"\b([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,})\b", text)
        if email_match:
            entities["email"] = email_match.group(1).lower()

        password_match = re.search(r"\bpassword\s+([^\s]+)\b", text, flags=re.IGNORECASE)
        if password_match:
            entities["password"] = password_match.group(1)

        item_match = re.search(r"\bitem\s+([A-Za-z0-9_-]+)\b", text, flags=re.IGNORECASE)
        if item_match:
            entities["item_code"] = item_match.group(1).upper()

        qty_match = re.search(r"\b(?:quantity|qty)\s*(?:to|=)?\s*([0-9]+(?:\.[0-9]+)?)\b", text, flags=re.IGNORECASE)
        if qty_match:
            qty_raw = qty_match.group(1)
            entities["quantity"] = int(qty_raw) if qty_raw.isdigit() else float(qty_raw)

        return entities

    @staticmethod
    def _confidence(score: int) -> float:
        return round(min(0.99, 0.45 + (score * 0.12)), 2)

    @staticmethod
    def _has_value(value: Any) -> bool:
        if value is None:
            return False
        if isinstance(value, str) and not value.strip():
            return False
        return True
