import asyncio
import hashlib
import json
import secrets
import time

from mcp.server.fastmcp import Context, FastMCP

from ..auth import user_token
from ..commerce_client import request
from ..config import CONFIRMATION_TTL_SECONDS
from ..jwt_utils import token_subject


_confirmations = {}
_confirmation_locks = {}


def fingerprint(cart):
    canonical = json.dumps(
        cart,
        sort_keys=True,
        separators=(",", ":"),
        default=str,
    )
    return hashlib.sha256(canonical.encode()).hexdigest()


def register(mcp: FastMCP):

    @mcp.tool()
    async def preview_order(ctx: Context) -> dict:
        """Validate cart and return an expiring confirmation ID. Show preview and wait for user's explicit yes."""
        token = await user_token(ctx)
        preview = await request("GET", "/api/orders/preview", token)

        if not preview.get("cart", {}).get("items"):
            raise ValueError("Cart is empty")

        confirmation_id = secrets.token_urlsafe(32)

        _confirmations[confirmation_id] = {
            "sub": token_subject(token),
            "cart": fingerprint(preview["cart"]),
            "exp": time.time() + CONFIRMATION_TTL_SECONDS,
            "preview": preview,
            "used": False,
        }

        _confirmation_locks[confirmation_id] = asyncio.Lock()

        return {
            "confirmation_id": confirmation_id,
            "expires_in_seconds": CONFIRMATION_TTL_SECONDS,
            "order_preview": preview,
            "instruction": (
                "Show the full preview and wait for explicit user "
                "approval before place_order."
            ),
        }

    @mcp.tool()
    async def place_order(
        ctx: Context,
        confirmation_id: str,
        confirm_high_value: bool = False,
        address: str | None = None,
    ) -> dict:
        """Place only against a valid, unexpired, unused preview confirmation belonging to this user."""

        token = await user_token(ctx)

        rec = _confirmations.get(confirmation_id)

        if not rec or rec["used"]:
            raise ValueError(
                "Invalid or already-used confirmation. Call preview_order again."
            )

        if rec["exp"] <= time.time():
            _confirmations.pop(confirmation_id, None)
            _confirmation_locks.pop(confirmation_id, None)
            raise ValueError("Confirmation expired. Preview again.")

        if rec["sub"] != token_subject(token):
            raise ValueError("Confirmation belongs to another user")

        lock = _confirmation_locks.get(confirmation_id)

        if lock is None:
            raise ValueError(
                "Invalid or already-used confirmation. Call preview_order again."
            )

        async with lock:

            # Recheck after acquiring the lock. Another request may
            # have consumed the confirmation while this request waited.
            rec = _confirmations.get(confirmation_id)

            if not rec or rec["used"]:
                raise ValueError(
                    "Invalid or already-used confirmation. Call preview_order again."
                )

            if rec["exp"] <= time.time():
                _confirmations.pop(confirmation_id, None)
                _confirmation_locks.pop(confirmation_id, None)
                raise ValueError("Confirmation expired. Preview again.")

            cart = await request("GET", "/api/cart", token)

            if fingerprint(cart) != rec["cart"]:
                raise ValueError(
                    "Cart changed after preview. Preview again."
                )

            if (
                rec["preview"].get("high_value_confirmation_required")
                and not confirm_high_value
            ):
                raise ValueError(
                    "Order exceeds ₹2,000; obtain explicit additional approval"
                )

            payload = {
                "confirm_high_value": confirm_high_value,
            }

            if address:
                payload["address"] = address

            # Consume before the backend POST. If the request fails
            # or times out, do not risk replaying an uncertain order.
            rec["used"] = True

            try:
                result = await request(
                    "POST",
                    "/api/orders",
                    token,
                    json=payload,
                    order_service=True,
                )
                return result
            finally:
                _confirmations.pop(confirmation_id, None)
                _confirmation_locks.pop(confirmation_id, None)

    @mcp.tool()
    async def track_order(ctx: Context, order_id: str) -> dict:
        """Track an order owned by the authenticated user."""
        return await request(
            "GET",
            f"/api/orders/{order_id}",
            await user_token(ctx),
        )

    @mcp.tool()
    async def cancel_order(ctx: Context, order_id: str) -> dict:
        """Cancel an order when its current lifecycle stage allows cancellation."""
        return await request(
            "POST",
            f"/api/orders/{order_id}/cancel",
            await user_token(ctx),
        )
