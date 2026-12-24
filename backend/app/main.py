from fastapi import FastAPI
from sqlalchemy import text
from app.api.restaurants import router as restaurants_router
from app.api.auth import router as auth_router
from app.api.cart import router as cart_router
from app.api.orders import router as orders_router
# Import all models so SQLAlchemy metadata includes the new commerce tables.
from app import models  # noqa: F401
from app.db.session import engine

app = FastAPI(title="Twiggy Genie Commerce API", version="0.1.0")
app.include_router(restaurants_router)
app.include_router(auth_router)
app.include_router(cart_router)
app.include_router(orders_router)

@app.get("/health", tags=["system"])
def health():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return {"status": "ok", "database": "connected"}
    except Exception as exc:
        return {"status": "degraded", "database": "unavailable", "detail": str(exc)}
