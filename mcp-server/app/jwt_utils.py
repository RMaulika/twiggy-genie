import base64,json
def token_subject(token:str)->str:
    try:
        _,p,_=token.split("."); p += "="*(-len(p)%4); return str(json.loads(base64.urlsafe_b64decode(p))["sub"])
    except Exception as e: raise ValueError("Malformed bearer token") from e
