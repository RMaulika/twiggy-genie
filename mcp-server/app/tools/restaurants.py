
from mcp.server.fastmcp import Context, FastMCP

from ..auth import user_token
from ..commerce_client import request


def register(mcp: FastMCP):

    @mcp.tool()
    async def search_restaurants(
        ctx: Context,
        city: str | None = None,
        cuisine: str | None = None,
        min_rating: float | None = None,
        is_open: bool | None = None,
        include_closed: bool = False,
        price_band_max: int | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> dict:
        """Search restaurants by city, cuisine, rating, availability and price band."""

        token = await user_token(ctx)

        params = {
            "city": city,
            "cuisine": cuisine,
            "min_rating": min_rating,
            "is_open": is_open,
            "include_closed": include_closed,
            "price_band_max": price_band_max,
            "limit": limit,
            "offset": offset,
        }

        params = {
            key: value
            for key, value in params.items()
            if value is not None
        }

        return await request(
            "GET",
            "/api/restaurants",
            token,
            params=params,
        )

    @mcp.tool()
    async def get_menu(
        ctx: Context,
        restaurant_id: str,
        veg_type: str | None = None,
        jain_friendly: bool | None = None,
        max_price: int | None = None,
        max_spice_level: int | None = None,
    ) -> dict:
        """Get a restaurant menu with dietary, Jain, price and spice filters."""

        token = await user_token(ctx)

        params = {
            "veg_type": veg_type,
            "jain_friendly": jain_friendly,
            "max_price": max_price,
            "max_spice_level": max_spice_level,
        }

        params = {
            key: value
            for key, value in params.items()
            if value is not None
        }

        return await request(
            "GET",
            f"/api/restaurants/{restaurant_id}/menu",
            token,
            params=params,
        )
