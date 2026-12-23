from fastapi import FastAPI
from sqlalchemy import text
from app.api.restaurants import router as restaurants_router
from app.db.session import engine

app = FastAPI(title="Twiggy Genie Commerce API", version="0.1.0")
app.include_router(restaurants_router)

@app.get("/health", tags=["system"])
def health():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return {"status": "ok", "database": "connected"}
    except Exception as exc:
        return {"status": "degraded", "database": "unavailable", "detail": str(exc)}
