import unittest
from unittest.mock import AsyncMock, patch

from app.server import mcp
from app.tools import orders


class OrderSafetyTests(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        orders._confirmations.clear()
        self.place_order = mcp._tool_manager.get_tool("place_order").fn
        self.ctx = object()
        self.cart = {"items": [{"item_id": "item-1", "quantity": 1}]}
        self.confirmation_id = "test-confirmation"

        self.user_patch = patch(
            "app.tools.orders.user_token",
            new_callable=AsyncMock,
            return_value="test-token"
        )
        self.user_patch.start()
        self.addCleanup(self.user_patch.stop)

        self.subject_patch = patch(
            "app.tools.orders.token_subject",
            return_value="user-1"
        )
        self.subject_patch.start()
        self.addCleanup(self.subject_patch.stop)

    def add_confirmation(self, **overrides):
        record = {
            "sub": "user-1",
            "cart": orders.fingerprint(self.cart),
            "exp": 9999999999,
            "preview": {"high_value_confirmation_required": False},
            "used": False,
        }
        record.update(overrides)
        orders._confirmations[self.confirmation_id] = record

    async def test_expired_confirmation(self):
        self.add_confirmation(exp=10)

        with patch("app.tools.orders.time.time", return_value=100):
            with patch("app.tools.orders.request", new_callable=AsyncMock) as req:
                with self.assertRaisesRegex(ValueError, "expired"):
                    await self.place_order(
                        self.ctx, self.confirmation_id
                    )
                req.assert_not_awaited()

    async def test_wrong_user(self):
        self.add_confirmation(sub="another-user")

        with patch("app.tools.orders.request", new_callable=AsyncMock) as req:
            with self.assertRaisesRegex(ValueError, "another user"):
                await self.place_order(
                    self.ctx, self.confirmation_id
                )
            req.assert_not_awaited()

    async def test_changed_cart(self):
        self.add_confirmation()
        changed_cart = {"items": [{"item_id": "item-2", "quantity": 1}]}

        with patch(
            "app.tools.orders.request",
            new_callable=AsyncMock,
            return_value=changed_cart
        ) as req:
            with self.assertRaisesRegex(ValueError, "Cart changed"):
                await self.place_order(
                    self.ctx, self.confirmation_id
                )

            self.assertEqual(req.await_count, 1)
            self.assertEqual(req.await_args.args[1], "/api/cart")

    async def test_confirmation_cannot_be_reused(self):
        self.add_confirmation()

        with patch(
            "app.tools.orders.request",
            new_callable=AsyncMock,
            side_effect=[self.cart, {"order_id": "mock-order"}]
        ) as req:
            result = await self.place_order(
                self.ctx, self.confirmation_id
            )

            self.assertEqual(result["order_id"], "mock-order")
            self.assertEqual(req.await_count, 2)

            with self.assertRaisesRegex(ValueError, "Invalid or already-used"):
                await self.place_order(
                    self.ctx, self.confirmation_id
                )

            self.assertEqual(req.await_count, 2)

    async def test_high_value_requires_extra_approval(self):
        self.add_confirmation(
            preview={"high_value_confirmation_required": True}
        )

        with patch(
            "app.tools.orders.request",
            new_callable=AsyncMock,
            return_value=self.cart
        ) as req:
            with self.assertRaisesRegex(ValueError, "exceeds"):
                await self.place_order(
                    self.ctx, self.confirmation_id
                )

            self.assertEqual(req.await_count, 1)
            self.assertEqual(req.await_args.args[1], "/api/cart")


if __name__ == "__main__":
    unittest.main(verbosity=2)
