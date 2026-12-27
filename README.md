# Twiggy Genie – AI-Powered Food Ordering Assistant


## 🌐 Live Demo

**Try Twiggy-Genie here:**

[🚀 Open Twiggy-Genie](https://twiggy-genie-frontend-topaz.vercel.app/)

Explore restaurants, browse menus, manage your cart, and preview orders using our deployed application.



Twiggy Genie is a full-stack food ordering application that I developed to make restaurant discovery and ordering easier through a conversational AI assistant.

Users can search for restaurants, explore menus, manage their carts and place orders. The project uses a FastAPI backend, PostgreSQL database, MCP server, AI agent service and React frontend.

**Project Status:** M7 submission-readiness candidate. Local component tests and static preflight checks have been completed. Hosted deployment and full end-to-end evaluation are still pending.

## Features

- **Restaurant Discovery:** Search for restaurants using city, cuisine and other supported filters.
- **User Authentication:** Register, log in and manage user profiles.
- **Personalized Ordering:** Apply dietary preferences, allergen restrictions, city and budget constraints.
- **Cart Management:** Add, update, view and remove items from the cart.
- **Order Management:** Preview, place, track and cancel eligible orders.
- **AI Assistant:** Understand natural-language requests and select the appropriate tools.
- **MCP Integration:** Connect the AI agent to eight commerce tools through Streamable HTTP.
- **Order Safety:** Require explicit user approval before placing orders and validate confirmation requests.
- **Evaluation Support:** Include test cases, safety checks and evaluation scripts.

## Technology Stack

| Component | Technologies |
|---|---|
| Frontend | React, Vite, JavaScript |
| Backend | Python, FastAPI, SQLAlchemy |
| Database | PostgreSQL 16 |
| AI Agent | Python, FastAPI, OpenAI-compatible chat completions |
| Tool Integration | Model Context Protocol (MCP) |
| Deployment Configuration | Docker, Docker Compose, Nginx |

## System Architecture

```text
User
 |
 v
React + Vite Frontend
 |
 +----------------------+
 |                      |
 v                      v
Commerce API        Agent Service
(:8000)             (:8002)
 |                      |
 v                      v
PostgreSQL           LLM Provider
                        |
                        v
                    MCP Server
                     (:8001)
                        |
                        v
                   Commerce API
                        |
                        v
                    PostgreSQL
```

The Commerce API handles authentication, authorization, cart validation, dietary restrictions, allergen checks and order creation.

The AI agent understands user requests and decides which tools to use. Important operations, especially order placement, are still validated by the backend rather than relying on the AI model alone.

## MCP Tools

The MCP server provides the following eight tools:

1. `search_restaurants`
2. `get_menu`
3. `add_to_cart`
4. `view_cart`
5. `preview_order`
6. `place_order`
7. `track_order`
8. `cancel_order`

The agent discovers the available tools dynamically and forwards the authenticated user's bearer token when making requests.

## Repository Structure

```text
Twiggy-Genie/
│
├── agent-service/    # AI agent and approval handling
├── backend/          # FastAPI commerce API
├── dataset/          # Restaurant, dish and intent data
├── frontend/         # React + Vite application
├── mcp-server/       # MCP server and commerce tools
├── docs/             # Test logs and AI usage documentation
├── scripts/          # Static preflight checks
│
├── docker-compose.yml
├── ARCHITECTURE.md
├── FEATURE_STATUS.md
└── README.md
```

## Running the Project Locally

### Prerequisites

Before running the application, make sure you have:

- Python 3.11 or later
- Node.js 20 or later
- Docker Desktop or Docker Engine with Compose v2
- An OpenAI-compatible API key for the AI assistant

### 1. Set Up Environment Variables

Copy the example environment files:

```powershell
Copy-Item .env.example .env
Copy-Item backend/.env.example backend/.env
Copy-Item mcp-server/.env.example mcp-server/.env
Copy-Item agent-service/.env.example agent-service/.env
Copy-Item frontend/.env.example frontend/.env
```

Update the environment variables with your local configuration before starting the application. Never commit real credentials or API keys to GitHub.

### 2. Start the Application

From the project root, run:

```powershell
docker compose up --build
```

Once the services have started, the application can be accessed locally:

| Service | URL |
|---|---|
| Frontend | http://localhost:8080 |
| Commerce API | http://localhost:8000 |
| API Documentation | http://localhost:8000/docs |
| MCP Endpoint | http://localhost:8001/mcp |
| Agent Health | http://localhost:8002/health |

The current Docker Compose setup is intended for local development and demonstration, not production deployment.

### 3. Running Individual Services

Each service also has its own README with setup instructions:

- `mcp-server/README.md`
- `agent-service/README.md`
- `frontend/README.md`

Backend setup instructions are included in this document.

## Testing

I ran the following local checks during the M7 development work.

To run the static preflight check:

```powershell
python scripts/preflight.py
```

The recorded results from 27 December 2026 are:

| Component | Result |
|---|---|
| Agent-service tests | 14 passed |
| MCP order-safety tests | 7 passed |
| Backend tests | 14 passed |
| Static preflight | Passed |

The backend integration tests used a separate `twiggy_genie_test` database, keeping the development database separate.

These results cover local component tests and static checks. Full end-to-end testing, hosted deployment and complete live AI/MCP evaluation have not yet been verified.

For more details, see `docs/TEST_LOG.md`.

## Security and Known Limitations

Some of the important safety measures implemented in the project include:

- Backend authentication and authorization.
- Application-level validation of dietary preferences and allergen restrictions.
- Treating restaurant and menu descriptions as untrusted input.
- Keeping the AI API key on the server side.
- Requiring explicit approval before placing orders.
- Checking confirmation ownership, expiry, cart changes and reuse.

There are also a few limitations to be aware of:

- Pending agent approvals and MCP confirmation records are stored in process memory.
- The current confirmation lock does not coordinate across multiple application processes or replicas.
- Browser token storage is intended for local demonstration.
- A production deployment would need durable shared approval storage, HTTPS, secure session handling, managed secrets, rate limiting and monitoring.

## Project Documentation

- [Architecture](ARCHITECTURE.md)
- [Feature Status](FEATURE_STATUS.md)
- [Test Log](docs/TEST_LOG.md)
- [AI Usage Log](docs/AI_USAGE_LOG.md)

## Development Note

I developed Twiggy Genie as an individual project, working on its frontend, backend, database integration, MCP server and AI agent.

I also used AI tools during development for guidance, debugging and improvements. I reviewed and tested the implementation as part of the development process.

The project is a work in progress, and I plan to continue improving its deployment, testing and reliability.

---

**Twiggy Genie – Making food ordering more intelligent, personalized and reliable.**