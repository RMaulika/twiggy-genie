# Twiggy Genie Web App — Milestone 4

React + Vite user interface for the M1/M2 Commerce API and M3 MCP service.

## Features
- Sign up / sign in; token is kept in browser local storage for this local demo.
- Browse restaurants by city and cuisine; inspect restaurant menus.
- Add dishes, adjust quantities and view a user-scoped cart.
- Order preview, delivery estimate and explicit confirm button.
- Track an order by its public ID.
- Genie chat panel with action/activity visibility.

## Run (PowerShell)
1. Start PostgreSQL and the backend as described in the root README.
2. Start the M3 MCP server in a separate terminal.
3. Open another terminal:

```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```

Open `http://localhost:5173`.

`VITE_API_URL` defaults to `http://127.0.0.1:8000`. `VITE_MCP_URL` documents the M3 Streamable HTTP endpoint. The current browser UI invokes the authenticated Commerce REST API directly for its shopping actions; the MCP server remains independently available to MCP hosts at `/mcp`. This milestone does not claim that the browser chat is an LLM-backed MCP client. The chat currently routes a small set of common requests to the commerce API and guides the user through explicit order review.

## Notes
- For local development only. Configure HTTPS, secure token storage, CORS allow-list, rate limits and production secrets before deployment.
- The M4 bundle enables a narrow local CORS allow-list (`http://localhost:5173` and `http://127.0.0.1:5173`) in the backend. Do not use wildcard origins with credentials.
- High-value confirmation behavior is enforced by the backend; the UI displays a second warning and passes the confirmation flag only when the preview requires it. Review the API's confirmation contract before production use.
- No external LLM API key is required for this milestone.
