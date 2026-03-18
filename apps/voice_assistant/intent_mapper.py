from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class IntentSpec:
    name: str
    action: str
    required_entities: tuple[str, ...]
    mutating: bool
    description: str


INTENT_SPECS: dict[str, IntentSpec] = {
    "putaway": IntentSpec(
        name="putaway",
        action="inventory_putaway",
        required_entities=("gr_number", "bin"),
        mutating=True,
        description="Move received material from GR to a storage bin.",
    ),
    "create_user": IntentSpec(
        name="create_user",
        action="user_create",
        required_entities=("user_name", "role", "email", "password"),
        mutating=True,
        description="Create a user record with a role.",
    ),
    "update_inventory": IntentSpec(
        name="update_inventory",
        action="inventory_update_quantity",
        required_entities=("item_code", "quantity"),
        mutating=True,
        description="Set inventory quantity for an item.",
    ),
}


def get_intent_spec(intent: str | None) -> IntentSpec | None:
    if not intent:
        return None
    return INTENT_SPECS.get(intent)


def required_entities_for_intent(intent: str | None) -> tuple[str, ...]:
    spec = get_intent_spec(intent)
    if not spec:
        return ()
    return spec.required_entities


def is_mutating_intent(intent: str | None) -> bool:
    spec = get_intent_spec(intent)
    return bool(spec and spec.mutating)
