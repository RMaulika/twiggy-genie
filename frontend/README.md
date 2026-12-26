# Twiggy Genie — Frontend Application

The Twiggy Genie frontend is a web-based food-ordering interface built using React and Vite.

It allows users to interact with the Commerce API, browse restaurants, manage shopping carts, review orders and use the Genie assistant interface.

## Features

- User registration and login.
- Restaurant discovery by city and cuisine.
- Restaurant menu browsing.
- User profile and dietary preference management.
- Allergen-aware food ordering.
- Add, update and remove cart items.
- Order preview and explicit confirmation.
- Order tracking and cancellation of eligible orders.
- Genie chat interface with activity visibility.

## Technology Stack

- React
- Vite
- JavaScript
- CSS
- Fetch/API integration

## Requirements

- Node.js 20+
- npm
- Running Twiggy Genie backend services

## Setup — Windows PowerShell

From the repository root:

```powershell
cd frontend
npm install
```

Create the local environment file:

```powershell
Copy-Item .env.example .env
```

Configure the appropriate service URLs in `.env`.

Important frontend configuration variables may include:

- `VITE_API_URL`
- `VITE_AGENT_URL`
- `VITE_MCP_URL`

Use the values and variable names defined by the current frontend source and `.env.example`.

Never store API keys, JWT signing secrets or private credentials in frontend environment variables. Vite exposes `VITE_` variables to browser code.

## Start the Development Server

```powershell
npm run dev
```

Open:

```text
http://localhost:5173
```

## Production Build

Create a production build:

```powershell
npm run build
```

The generated production assets are placed in the configured Vite build directory.

## Application Integration

The frontend communicates with the authenticated Commerce REST API for core shopping operations.

The Agent Service provides the conversational AI workflow and communicates with the MCP server to discover and invoke commerce tools.

The MCP server remains independently accessible to MCP-compatible clients.

The browser should not receive the server-side LLM API key.

## Order Confirmation

The frontend presents order previews and confirmation warnings.

The backend and MCP server remain responsible for final order validation and authorization. UI confirmation alone must never be treated as proof of authorization.

High-value orders require the additional approval flow enforced by the application.

## Security Considerations

- Browser token storage is intended for the local demonstration.
- Use HTTPS for hosted environments.
- Configure exact CORS origins.
- Never expose server-side secrets through Vite environment variables.
- Review secure session and token storage before production use.

## Current Limitations

The frontend and AI agent are separate application components. The browser's direct Commerce API operations should not be described as direct LLM-to-MCP calls.

Hosted deployment and complete browser-to-agent-to-MCP end-to-end testing remain outstanding.

For the complete project setup, see the root `README.md`.