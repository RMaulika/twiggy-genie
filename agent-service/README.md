# Genie Agent Service — M7

The Genie Agent Service is the AI orchestration component of Twiggy Genie. It provides a conversational interface that interprets user requests, discovers available MCP tools and coordinates food-ordering operations.

The service is built using Python and FastAPI and connects to an OpenAI-compatible chat-completions provider.

## Responsibilities

- Understand natural-language food-ordering requests.
- Discover MCP tools dynamically at runtime.
- Select and invoke relevant tools.
- Forward the authenticated user's Commerce bearer token to the MCP server.
- Maintain pending order-preview and approval state.
- Return assistant responses and tool activity to the frontend.

## Architecture

```text
React Frontend
      |
      v
Agent Service (FastAPI)
      |
      +------> OpenAI-compatible LLM
      |
      v
MCP Streamable HTTP Client
      |
      v
MCP Server
      |
      v
Commerce API
```

The model API key is stored on the server and must never be exposed to the browser.

## Requirements

- Python 3.11+
- Access to the Twiggy Genie Commerce API
- Running MCP server
- OpenAI-compatible API credentials

## Setup — Windows PowerShell

From the repository root:

```powershell
cd agent-service

python -m venv .venv
.venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

For development and testing dependencies:

```powershell
pip install -r requirements-dev.txt
```

Copy the environment template:

```powershell
Copy-Item .env.example .env
```

Configure the required provider settings in `.env`.

Important variables include:

- `OPENAI_API_KEY`
- `OPENAI_MODEL`
- `OPENAI_BASE_URL` (optional)
- `MCP_URL`
- `COMMERCE_API_URL`

Use the actual variable names and defaults defined in the current `.env.example` and application configuration.

## Run the Service

Start the service:

```powershell
python -m app.main
```

Health endpoint:

```text
http://127.0.0.1:8002/health
```

The frontend should be configured with the appropriate agent service URL.

## Order Approval and Safety

Twiggy Genie uses a multi-stage order confirmation process.

1. The user requests an order.
2. The agent obtains an order preview through MCP.
3. The user must provide an explicit affirmative response.
4. For high-value orders, an additional approval is required.
5. The agent supplies the confirmation reference to the MCP server.
6. The MCP server independently validates the confirmation before requesting order placement.

The model cannot invent the confirmation ID. The application manages pending confirmation state.

Ambiguous or negative responses must not authorize order placement.

## Security Responsibilities

- Forward the authenticated user's bearer token.
- Do not expose model API credentials to the frontend.
- Do not rely on model output for authorization.
- Treat restaurant and menu descriptions as untrusted content.
- Keep order validation and final authorization in deterministic backend/MCP logic.

## Testing

Run the agent-service test suite:

```powershell
python -m pytest tests/ -v
```

The local verification recorded on 27 December 2026 completed with:

- 14 tests passed.
- Exit code 0.

## Known Limitations

- Pending approval state is process-local.
- Restarting the service loses pending approval state.
- Multiple workers or replicas can have inconsistent approval state.
- Shared durable storage and atomic state transitions are required before production scaling.

This service is currently intended for a single-instance demonstration.

For complete system information, see the root `README.md` and `ARCHITECTURE.md`.