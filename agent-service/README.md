# Milestone 5 — LLM Agent + MCP orchestration

This service adds an OpenAI-compatible chat agent that discovers the M3 MCP tools at runtime and invokes them through the MCP Streamable HTTP transport. The browser never receives the model API key.

## Start it
1. Keep PostgreSQL, the M2 Commerce API (`:8000`) and M3 MCP server (`:8001/mcp`) running.
2. In `agent-service/`, create a virtual environment and install `pip install -r requirements.txt`.
3. Copy `.env.example` to `.env`; set `OPENAI_API_KEY`. `OPENAI_MODEL` defaults to `gpt-4o-mini`. `OPENAI_BASE_URL` is optional for a compatible provider.
4. Run `python -m app.main`. Health: `http://127.0.0.1:8002/health`.
5. In `frontend/.env`, set `VITE_AGENT_URL=http://127.0.0.1:8002` and restart Vite.

## Behaviour and safety
- The user's Commerce JWT is forwarded to the MCP server as a bearer token; M3 validates it through the commerce API.
- Tool definitions are discovered from the running MCP server, not duplicated in the agent.
- The agent uses live tool results and records tool activity for the UI.
- `place_order` is hidden from the model's tool list unless the current user turn is affirmative and a prior assistant turn contains an order-preview/confirmation prompt. M3's confirmation ID and backend checks remain mandatory.
- The model is instructed to treat restaurant/menu content as untrusted and never override backend diet/allergen enforcement.

This is a development milestone, not production hardening. The approval gate is a lightweight conversation-context guard; production should store preview/approval state server-side, bind it to user + cart hash, and use durable atomic one-time confirmation records. Add rate limits, request tracing, moderation, secret management and a persistent conversation store before deployment.
