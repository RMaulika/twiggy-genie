import logging
import traceback

from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .config import ALLOWED_ORIGINS, AGENT_HOST, AGENT_PORT
from .schemas import ChatRequest
from .agent import run_agent

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Twiggy Genie Agent", version="0.5.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type"]
)

@app.get("/health")
async def health():
    return {"status": "ok", "service": "twiggy-agent"}

@app.post("/api/agent/chat")
async def chat(body: ChatRequest, authorization: str | None = Header(default=None)):
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Sign in before using Genie chat.")

    token = authorization.split(" ", 1)[1].strip()

    if not token:
        raise HTTPException(status_code=401, detail="Missing bearer token.")

    try:
        return await run_agent(body.messages, token)
    except RuntimeError as e:
        logger.exception("Agent runtime error")
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        logger.exception("Unexpected agent error")
        traceback.print_exc()
        raise HTTPException(
            status_code=502,
            detail=f"Agent request failed: {type(e).__name__}: {e}"
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host=AGENT_HOST, port=AGENT_PORT, reload=True)
