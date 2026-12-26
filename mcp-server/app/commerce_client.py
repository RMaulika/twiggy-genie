
import httpx

from .config import COMMERCE_API_URL, MCP_ORDER_SERVICE_SECRET


class CommerceAPIError(Exception):
    def __init__(self, status_code, detail):
        self.status_code = status_code
        self.detail = detail
        super().__init__(str(detail))


async def request(
    method,
    path,
    token,
    params=None,
    json=None,
    order_service=False,
):
    headers = {"Authorization": f"Bearer {token}"}

    if order_service:
        if not MCP_ORDER_SERVICE_SECRET:
            raise RuntimeError("MCP order service secret is not configured")

        headers["X-MCP-Order-Service"] = MCP_ORDER_SERVICE_SECRET

    async with httpx.AsyncClient(
        base_url=COMMERCE_API_URL,
        timeout=20,
    ) as client:
        response = await client.request(
            method,
            path,
            headers=headers,
            params=params,
            json=json,
        )

    try:
        data = response.json()
    except Exception:
        data = {"detail": response.text}

    if response.is_error:
        raise CommerceAPIError(
            response.status_code,
            data.get("detail", data),
        )

    return data
