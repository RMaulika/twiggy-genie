import hashlib
import re
from dataclasses import dataclass
from typing import Optional


@dataclass
class PendingOrder:
    confirmation_id: str
    high_value: bool
    stage: str = "awaiting_order_confirmation"


_pending_orders: dict[str, PendingOrder] = {}


def user_key(bearer: str) -> str:
    return hashlib.sha256(bearer.encode()).hexdigest()


def get_pending(bearer: str) -> Optional[PendingOrder]:
    return _pending_orders.get(user_key(bearer))


def save_pending(bearer: str, confirmation_id: str, high_value: bool) -> None:
    _pending_orders[user_key(bearer)] = PendingOrder(
        confirmation_id=confirmation_id,
        high_value=high_value
    )


def clear_pending(bearer: str) -> None:
    _pending_orders.pop(user_key(bearer), None)


def classify_approval(message: str) -> str:
    text = message.lower().replace("'", "")
    text = re.sub(r"[^a-z0-9 ]", " ", text)
    text = " ".join(text.split())

    affirmative = {
        "yes", "yes place it", "yes place the order",
        "place it", "place the order", "confirm",
        "confirm order", "confirm the order",
        "go ahead", "proceed", "i approve", "i confirm", "yes confirm"
    }

    negative = {
        "no", "no cancel", "no cancel the order",
        "no cancel order", "cancel", "cancel the order", "reject",
        "reject this order", "no i reject this order", "dont place it",
        "do not place it", "do not place the order", "do not proceed", "stop"
    }

    if text in affirmative:
        return "yes"
    if text in negative:
        return "no"
    return "ambiguous"


def resolve_approval(bearer: str, message: str) -> str:
    pending = get_pending(bearer)

    if pending is None:
        return "no_pending"

    decision = classify_approval(message)

    if decision == "no":
        clear_pending(bearer)
        return "rejected"

    if decision == "ambiguous":
        return "ambiguous"

    if pending.stage == "awaiting_order_confirmation":
        if pending.high_value:
            pending.stage = "awaiting_high_value_confirmation"
            return "needs_high_value_approval"

        return "authorized"

    if pending.stage == "awaiting_high_value_confirmation":
        return "authorized_high_value"

    return "ambiguous"
