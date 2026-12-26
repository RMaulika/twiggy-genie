import httpx
from .config import COMMERCE_API_URL
class CommerceAPIError(Exception):
    def __init__(self,status_code,detail): self.status_code=status_code; self.detail=detail; super().__init__(str(detail))
async def request(method,path,token,params=None,json=None):
    async with httpx.AsyncClient(base_url=COMMERCE_API_URL,timeout=20) as c:
        r=await c.request(method,path,headers={"Authorization":f"Bearer {token}"},params=params,json=json)
    try: data=r.json()
    except Exception: data={"detail":r.text}
    if r.is_error: raise CommerceAPIError(r.status_code,data.get("detail",data))
    return data
