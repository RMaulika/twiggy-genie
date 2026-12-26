# Twiggy Genie — MCP Server

The Twiggy Genie MCP Server provides a Model Context Protocol (MCP) interface for the food-ordering application.

It exposes eight commerce tools through Streamable HTTP and forwards authenticated user requests to the FastAPI Commerce API.

The MCP server acts as a tool adapter. The Commerce API remains the authoritative source for business logic, authorization and order creation.

## Features

- Streamable HTTP MCP endpoint.
- Eight required commerce tools.
- Authenticated requests using the user's bearer token.
- Integration with the Commerce REST API.
- Order-preview confirmation validation.
- User-bound confirmation records.
- Expiry and replay protection.
- Cart-fingerprint validation.
- Additional approval for high-value orders.

## Available MCP Tools

| Tool | Purpose |
|---|---|
| `search_restaurants` | Search restaurants |
| `get_menu` | Retrieve restaurant menus |
| `add_to_cart` | Add dishes to the user's cart |
| `view_cart` | View the current user's cart |
| `preview_order` | Generate an order preview |
| `place_order` | Submit an approved order |
| `track_order` | Retrieve order status |
| `cancel_order` | Cancel an eligible order |

These tool names are part of the required application interface and should not be changed without updating dependent components and tests.

## Technology Stack

- Python 3.11+
- FastAPI
- Official Python MCP SDK
- Streamable HTTP
- HTTP client integration
- Twiggy Genie Commerce API

## Requirements

- Python 3.11+
- Running PostgreSQL database
- Running Commerce API
- Configured MCP environment variables

## Setup — Windows PowerShell

From the repository root:

```powershell
cd mcp-server

python -m venv .venv
.venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

Copy the environment template:

```powershell
Copy-Item .env.example .env
```

Configure the required service URLs and authentication settings.

The MCP server and backend must use compatible JWT verification settings. Use the same configured JWT signing secret where the current implementation requires it.

## Run the Server

```powershell
python -m app.server
```

MCP Streamable HTTP endpoint:

```text
http://127.0.0.1:8001/mcp
```

Start the Commerce API before starting the MCP server.

## Order Confirmation and Safety

The order workflow uses a preview-before-placement design.

1. `preview_order` generates a confirmation reference.
2. The confirmation is associated with the authenticated user and cart fingerprint.
3. The confirmation has an expiry.
4. `place_order` checks the confirmation before requesting order creation.
5. Reused, expired, mismatched or invalid confirmations must be rejected.
6. High-value orders require an additional explicit approval.

The agent handles conversational approval, but the MCP server independently enforces confirmation requirements.

## Testing

From the MCP server directory:

```powershell
python -m unittest discover -s tests -v
```

The local order-safety test run recorded on 27 December 2026 completed with:

- 7 tests passed.
- Exit code 0.

The tests include expired confirmations, user mismatch, cart changes, confirmation reuse, high-value approval, concurrent requests and backend failure behavior.

## Security and Deployment Limitations

- Confirmation records are currently process-local.
- The per-confirmation asynchronous lock protects concurrent requests within one server process only.
- Multiple workers or replicas require shared durable state and atomic confirmation consumption.
- The Commerce API must remain the authority for user authorization and order validation.
- Do not expose internal credentials or JWT secrets to the frontend.

The current implementation is intended for a single-instance demonstration, not unrestricted production scaling.

For full system architecture and setup, see the root `README.md` and `ARCHITECTURE.md`.