# Architecture

## M1/M2 — Commerce backend

The FastAPI backend owns the commerce domain, including restaurant discovery, menus, carts, orders, and authorization. PostgreSQL stores the application data. Authenticated API requests use Commerce JWTs, and the backend remains the source of truth for commerce operations.

## M3 — MCP server

The MCP adapter exposes eight commerce tools over Streamable HTTP and forwards the caller's bearer token to the Commerce API.

Order confirmations are bound to the authenticated user subject and cart fingerprint. Confirmation IDs expire and are single-use. The current confirmation registry is in-memory and intended for local single-process testing; production requires shared persistent storage and atomic consumption.

## M4 — Web client

The Vite React client consumes the authenticated Commerce API for restaurant discovery, menu browsing, cart management, and order workflows. It presents recent commerce actions in the Genie activity panel.

The MCP server remains the Streamable HTTP endpoint for external MCP hosts. The browser chat is a lightweight command router, not a hosted LLM or a direct MCP client.

## M5 — Agent orchestration

The agent architecture is:

`Browser → Agent Service (:8002) → OpenAI-compatible Chat Completions + MCP Streamable HTTP Client → MCP Server (:8001) → Commerce API (:8000) → PostgreSQL`

The Commerce JWT flows from the browser to the Agent Service and then to the MCP server. The model API key remains server-side and is not exposed to the browser.

The Agent Service coordinates model responses and MCP tool execution while the Commerce API remains responsible for authorization and commerce data.

## M6 — Evaluation and safety

M6 adds evaluation and safety deliverables around the existing commerce and agent workflows. These include evaluation documentation, safety checks, and regression coverage for important application behavior.

The backend remains the authority for user identity, cart state, and order operations. The agent and MCP layers must not bypass backend authorization or treat model-generated output as authorization.

## M7 — Approval and order-safety hardening

M7 strengthens the two-stage approval workflow for high-value orders.

The Agent Service maintains pending approval state associated with the user. It distinguishes explicit affirmative approval from ambiguous, negative, or qualified responses. An ambiguous response must not authorize an order.

The MCP order-confirmation flow adds concurrency protection using an asynchronous lock around confirmation consumption and order submission. It rechecks confirmation validity, user ownership, and cart fingerprint before proceeding. A confirmation is consumed before the backend order request and is not reusable, including when the backend request fails.

### Current implementation limitations

- Agent pending-approval state is process-local and is not shared across multiple Agent Service workers.
- MCP confirmation state and its concurrency lock are process-local. The lock does not coordinate multiple MCP workers or server instances.
- Production deployment requires shared persistent state and atomic, cross-worker confirmation consumption.
- Local automated tests cover approval handling, confirmation validation, single-use behavior, concurrent requests, and backend failure handling. These tests do not constitute a complete production deployment or end-to-end evaluation.

## Request and trust boundaries

- **Browser:** Holds the user's authenticated Commerce session and sends requests to the Agent Service or Commerce API as appropriate.
- **Agent Service:** Orchestrates model interactions and MCP calls. Provider credentials remain server-side.
- **MCP Server:** Exposes commerce tools and forwards the caller's authentication context.
- **Commerce API:** Enforces authorization and owns commerce business logic.
- **PostgreSQL:** Persists commerce application data.

The model may help interpret user intent, but it is not an authorization authority. Order execution must follow the application's explicit approval and backend validation rules.