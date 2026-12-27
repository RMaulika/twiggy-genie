import os
from dotenv import load_dotenv

load_dotenv()

COMMERCE_API_URL = os.getenv(
    "COMMERCE_API_URL",
    "http://127.0.0.1:8000",
).rstrip("/")

CONFIRMATION_TTL_SECONDS = int(
    os.getenv("CONFIRMATION_TTL_SECONDS", "300")
)

MCP_HOST = os.getenv("MCP_HOST", "0.0.0.0")
MCP_PORT = int(os.getenv("PORT", os.getenv("MCP_PORT", "8001")))

MCP_ORDER_SERVICE_SECRET = os.getenv("MCP_ORDER_SERVICE_SECRET", "")