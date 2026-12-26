import hashlib,json,secrets,time
from mcp.server.fastmcp import Context,FastMCP
from ..auth import user_token
from ..commerce_client import request
from ..config import CONFIRMATION_TTL_SECONDS
from ..jwt_utils import token_subject
_confirmations={}
def fingerprint(cart): return hashlib.sha256(json.dumps(cart,sort_keys=True,separators=(",",":"),default=str).encode()).hexdigest()
def register(mcp:FastMCP):
 @mcp.tool()
 async def preview_order(ctx:Context)->dict:
  """Validate cart and return an expiring confirmation ID. Show preview and wait for user's explicit yes."""
  t=await user_token(ctx); preview=await request("GET","/api/orders/preview",t)
  if not preview.get("cart",{}).get("items"): raise ValueError("Cart is empty")
  cid=secrets.token_urlsafe(32); _confirmations[cid]={"sub":token_subject(t),"cart":fingerprint(preview["cart"]),"exp":time.time()+CONFIRMATION_TTL_SECONDS,"preview":preview,"used":False}
  return {"confirmation_id":cid,"expires_in_seconds":CONFIRMATION_TTL_SECONDS,"order_preview":preview,"instruction":"Show the full preview and wait for explicit user approval before place_order."}
 @mcp.tool()
 async def place_order(ctx:Context,confirmation_id:str,confirm_high_value:bool=False,address:str|None=None)->dict:
  """Place only against a valid, unexpired, unused preview confirmation belonging to this user."""
  t=await user_token(ctx); rec=_confirmations.get(confirmation_id)
  if not rec or rec["used"]: raise ValueError("Invalid or already-used confirmation. Call preview_order again.")
  if rec["exp"]<=time.time(): _confirmations.pop(confirmation_id,None); raise ValueError("Confirmation expired. Preview again.")
  if rec["sub"]!=token_subject(t): raise ValueError("Confirmation belongs to another user")
  cart=await request("GET","/api/cart",t)
  if fingerprint(cart)!=rec["cart"]: raise ValueError("Cart changed after preview. Preview again.")
  if rec["preview"].get("high_value_confirmation_required") and not confirm_high_value: raise ValueError("Order exceeds ₹2,000; obtain explicit additional approval")
  payload = {"confirm_high_value": confirm_high_value}

  if address:
    payload["address"] = address

  result = await request(
    "POST",
    "/api/orders",
    t,
    json=payload,
    order_service=True,
  )

  rec["used"] = True
  _confirmations.pop(confirmation_id, None)

  return result
 @mcp.tool()
 async def track_order(ctx:Context,order_id:str)->dict:
  """Track an order owned by the authenticated user."""
  return await request("GET",f"/api/orders/{order_id}",await user_token(ctx))
 @mcp.tool()
 async def cancel_order(ctx:Context,order_id:str)->dict:
  """Cancel an order when its current lifecycle stage allows cancellation."""
  return await request("POST",f"/api/orders/{order_id}/cancel",await user_token(ctx))
