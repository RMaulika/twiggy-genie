# Twiggy Genie MCP Server — M3

Exposes the eight required tools over Streamable HTTP and forwards each user's bearer token to the existing M2 Commerce API.

Tools: `search_restaurants`, `get_menu`, `add_to_cart`, `view_cart`, `preview_order`, `place_order`, `track_order`, `cancel_order`.

## Setup (PowerShell)
```powershell
cd mcp-server
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```
Set `JWT_SECRET` in `.env` to the same secret used by backend. Start M2 PostgreSQL and FastAPI first.

## Run
```powershell
python -m app.server
```
Endpoint: `http://127.0.0.1:8001/mcp` (Streamable HTTP).

## Test token
```powershell
$body = @{ diet="veg"; allergens=@("peanut"); city="Bengaluru"; budget=500 } | ConvertTo-Json
$r = Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/eval/token -ContentType "application/json" -Body $body
$token = $r.token
```
In MCP Inspector connect to the endpoint using Streamable HTTP and add request header `Authorization: Bearer <token>`.

## Confirmation safeguards
`preview_order` returns a random ID bound to JWT subject, exact cart fingerprint and expiry. `place_order` checks identity, expiry, replay and cart changes before calling M2 order creation. Above-₹2,000 orders require `confirm_high_value=true` after an additional explicit user approval.

**Deployment limitation:** confirmation records are in process memory for local single-process testing. Before production/multi-worker deployment, persist them in PostgreSQL and consume atomically.

The tool filter parameter names are based on the current M2 API contract. Verify them against `/docs` if your local code differs.
