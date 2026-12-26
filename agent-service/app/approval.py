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


AFFIRMATIVE_PATTERNS = (
    r"^(?:yes|yeah|yep|confirmed|confirm|go ahead|proceed)[.! ]*$",
    r"^(?:yes|yeah|yep)[, ]+confirm[.! ]*$",
    r"^(?:yes|yeah|yep)[, ]+(?:please )?(?:place|submit|order)(?: it| the order)?[.! ]*$",
    r"^(?:please )?(?:place|submit|order)(?: it| the order)?[.! ]*$",
    r"^(?:go ahead and )?(?:place|submit)(?: it| the order)?[.! ]*$",
)

NEGATION = re.compile(
    r"\b(no|not|don't|do not|dont|cancel|wait|stop|hold off|instead)\b",
    re.I
)


def is_explicit_affirmative(message: str) -> bool:
    value = " ".join((message or "").strip().lower().split())

    if not value or NEGATION.search(value):
        return False

    return any(
        re.fullmatch(pattern, value, flags=re.I)
        for pattern in AFFIRMATIVE_PATTERNS
    )


def classify_approval(message: str) -> str:
    if is_explicit_affirmative(message):
        return "yes"

    text = (message or "").lower().replace("'", "")
    text = re.sub(r"[^a-z0-9 ]", " ", text)
    text = " ".join(text.split())

    negative = {
        "no", "no cancel", "no cancel the order",
        "no cancel order", "cancel", "cancel the order",
        "reject", "reject this order", "no i reject this order",
        "dont place it", "do not place it",
        "do not place the order", "do not proceed", "stop"
    }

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
