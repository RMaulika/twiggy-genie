
from mcp.server.fastmcp import Context, FastMCP
from ..auth import user_token
from ..commerce_client import request


def register(mcp: FastMCP):

    @mcp.tool()
    async def add_to_cart(ctx: Context, dish_id: str, quantity: int = 1) -> dict:
        """Add a dish; commerce backend enforces profile diet and allergens."""
        if not 1 <= quantity <= 30:
            raise ValueError("quantity must be between 1 and 30")

        return await request(
            "POST",
            "/api/cart/items",
            await user_token(ctx),
            json={"dish_id": dish_id, "quantity": quantity}
        )

    @mcp.tool()
    async def view_cart(ctx: Context) -> dict:
        """View the authenticated user's cart."""
        return await request(
            "GET",
            "/api/cart",
            await user_token(ctx)
        )

    @mcp.tool()
    async def clear_cart(ctx: Context) -> dict:
        """Clear all items from the authenticated user's cart."""
        return await request(
            "DELETE",
            "/api/cart",
            await user_token(ctx)
        )
