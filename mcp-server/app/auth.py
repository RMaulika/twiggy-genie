from mcp.server.fastmcp import Context
from .commerce_client import request,CommerceAPIError
async def user_token(ctx:Context)->str:
    try: auth=ctx.request_context.request.headers.get("authorization","")
    except Exception: auth=""
    scheme,_,token=auth.partition(" ")
    if scheme.lower()!="bearer" or not token.strip(): raise ValueError("Authorization: Bearer <token> is required")
    try: await request("GET","/api/cart",token.strip())
    except CommerceAPIError as e:
        if e.status_code in (401,403): raise ValueError("Invalid or expired bearer token") from e
        raise
    return token.strip()
