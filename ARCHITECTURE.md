# Architecture

M1/M2 FastAPI + PostgreSQL owns commerce data and authorization. M3 MCP adapter exposes eight tools over Streamable HTTP and forwards the caller bearer token to M2. Confirmation IDs are bound to user subject and cart fingerprint, expire, and are single-use. Current confirmation registry is in-memory for local single-process testing; production requires PostgreSQL persistence and atomic consumption.


## M4 Web client
The Vite React client consumes the authenticated Commerce API for restaurant discovery, menu, cart and order workflows. It presents recent commerce actions in the Genie activity panel. M3 remains the Streamable HTTP MCP endpoint for external MCP hosts; the M4 browser chat is a lightweight command router, not a hosted LLM or direct MCP client.


## M5 Agent orchestration
Browser → Agent Service (:8002) → OpenAI-compatible chat completions + MCP Streamable HTTP client → M3 MCP Server (:8001) → M2 Commerce API (:8000) → PostgreSQL. The Commerce JWT flows from browser to agent to MCP server; the model API key remains server-side.
