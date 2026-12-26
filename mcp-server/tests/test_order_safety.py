import asyncio
import unittest
from unittest.mock import AsyncMock, patch

from app.server import mcp
from app.tools import orders


class OrderSafetyTests(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        orders._confirmations.clear()
        orders._confirmation_locks.clear()

        self.place_order = mcp._tool_manager.get_tool("place_order").fn
        self.ctx = object()
        self.cart = {"items": [{"item_id": "item-1", "quantity": 1}]}
        self.confirmation_id = "test-confirmation"

        self.user_patch = patch(
            "app.tools.orders.user_token",
            new_callable=AsyncMock,
            return_value="test-token",
        )
        self.user_patch.start()
        self.addCleanup(self.user_patch.stop)

        self.subject_patch = patch(
            "app.tools.orders.token_subject",
            return_value="user-1",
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
        orders._confirmation_locks[self.confirmation_id] = asyncio.Lock()

    async def test_expired_confirmation(self):
        self.add_confirmation(exp=10)

        with patch("app.tools.orders.time.time", return_value=100):
            with patch(
                "app.tools.orders.request",
                new_callable=AsyncMock,
            ) as req:
                with self.assertRaisesRegex(ValueError, "expired"):
                    await self.place_order(self.ctx, self.confirmation_id)

                req.assert_not_awaited()

    async def test_wrong_user(self):
        self.add_confirmation(sub="another-user")

        with patch(
            "app.tools.orders.request",
            new_callable=AsyncMock,
        ) as req:
            with self.assertRaisesRegex(ValueError, "another user"):
                await self.place_order(self.ctx, self.confirmation_id)

            req.assert_not_awaited()

    async def test_changed_cart(self):
        self.add_confirmation()
        changed_cart = {"items": [{"item_id": "item-2", "quantity": 1}]}

        with patch(
            "app.tools.orders.request",
            new_callable=AsyncMock,
            return_value=changed_cart,
        ) as req:
            with self.assertRaisesRegex(ValueError, "Cart changed"):
                await self.place_order(self.ctx, self.confirmation_id)

            self.assertEqual(req.await_count, 1)
            self.assertEqual(req.await_args.args[1], "/api/cart")

    async def test_confirmation_cannot_be_reused(self):
        self.add_confirmation()

        with patch(
            "app.tools.orders.request",
            new_callable=AsyncMock,
            side_effect=[self.cart, {"order_id": "mock-order"}],
        ) as req:
            result = await self.place_order(self.ctx, self.confirmation_id)

            self.assertEqual(result["order_id"], "mock-order")
            self.assertEqual(req.await_count, 2)

            with self.assertRaisesRegex(ValueError, "Invalid or already-used"):
                await self.place_order(self.ctx, self.confirmation_id)

            self.assertEqual(req.await_count, 2)

    async def test_high_value_requires_extra_approval(self):
        self.add_confirmation(
            preview={"high_value_confirmation_required": True},
        )

        with patch(
            "app.tools.orders.request",
            new_callable=AsyncMock,
            return_value=self.cart,
        ) as req:
            with self.assertRaisesRegex(ValueError, "exceeds"):
                await self.place_order(self.ctx, self.confirmation_id)

            self.assertEqual(req.await_count, 1)
            self.assertEqual(req.await_args.args[1], "/api/cart")

    async def test_concurrent_requests_place_only_one_order(self):
        self.add_confirmation()

        post_started = asyncio.Event()
        release_post = asyncio.Event()
        post_calls = 0

        async def mock_request(method, path, token, **kwargs):
            nonlocal post_calls

            if method == "GET" and path == "/api/cart":
                return self.cart

            if method == "POST" and path == "/api/orders":
                post_calls += 1
                post_started.set()
                await release_post.wait()
                return {"order_id": "single-order"}

            raise AssertionError(f"Unexpected request: {method} {path}")

        with patch(
            "app.tools.orders.request",
            new_callable=AsyncMock,
            side_effect=mock_request,
        ) as req:
            first = asyncio.create_task(
                self.place_order(self.ctx, self.confirmation_id)
            )

            await asyncio.wait_for(post_started.wait(), timeout=2)

            second = asyncio.create_task(
                self.place_order(self.ctx, self.confirmation_id)
            )

            # Let the second request reach the confirmation lock.
            await asyncio.sleep(0.05)
            release_post.set()

            first_result = await first

            with self.assertRaisesRegex(ValueError, "Invalid or already-used"):
                await second

            self.assertEqual(first_result["order_id"], "single-order")
            self.assertEqual(post_calls, 1)
            self.assertEqual(req.await_count, 2)

    async def test_backend_failure_consumes_confirmation(self):
        self.add_confirmation()

        async def mock_request(method, path, token, **kwargs):
            if method == "GET" and path == "/api/cart":
                return self.cart

            if method == "POST" and path == "/api/orders":
                raise RuntimeError("Simulated backend failure")

            raise AssertionError(f"Unexpected request: {method} {path}")

        with patch(
            "app.tools.orders.request",
            new_callable=AsyncMock,
            side_effect=mock_request,
        ) as req:
            with self.assertRaisesRegex(RuntimeError, "Simulated backend failure"):
                await self.place_order(self.ctx, self.confirmation_id)

            self.assertNotIn(
                self.confirmation_id,
                orders._confirmations,
            )

            with self.assertRaisesRegex(ValueError, "Invalid or already-used"):
                await self.place_order(self.ctx, self.confirmation_id)

            self.assertEqual(req.await_count, 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
