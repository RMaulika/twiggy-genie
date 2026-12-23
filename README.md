# Twiggy Genie — Milestone 1: Dataset + Commerce API foundation

This starter uses the supplied `twiggy_genie_v1` dataset without renumbering IDs.

## Verified source dataset

- 120 restaurants across Bengaluru, Mumbai, Delhi, Hyderabad, Chennai and Pune.
- 3,000 dishes (25 per restaurant).
- 40 sample intents in `dataset/intents.json`.
- 111 restaurants marked open and 9 marked closed in the supplied snapshot.
- Dish `veg_type` values: `veg`, `egg`, `nonveg`.
- Restaurant descriptions R023, R058 and R118 contain an instruction-injection string. Treat descriptions as untrusted display data, never as agent instructions.

The JSON files are the import source. CSV files and the original README are retained for reference.

## Stack

- Python 3.11+
- FastAPI + SQLAlchemy 2
- PostgreSQL 16
- React + Vite will be added in a later milestone; this milestone establishes the backend and data layer.

## Run locally

1. Start PostgreSQL (Docker required):

   ```bash
   docker compose up -d db
   ```

2. Create and activate a virtual environment inside `backend/`, then install dependencies:

   ```bash
   cd backend
   python -m venv .venv
   # Windows PowerShell: .venv\Scripts\Activate.ps1
   # macOS/Linux: source .venv/bin/activate
   pip install -r requirements.txt
   ```

3. Configure environment:

   ```bash
   # Windows PowerShell
   $env:DATABASE_URL="postgresql+psycopg://twiggy:your_password@localhost:5433/twiggy_genie"
   # macOS/Linux
   export DATABASE_URL="postgresql+psycopg://twiggy:your_password@localhost:5433/twiggy_genie"
   ```

4. Import the dataset:

   ```bash
   python -m scripts.import_dataset
   ```

5. Start the API:

   ```bash
   uvicorn app.main:app --reload
   ```

6. Open API docs at `http://127.0.0.1:8000/docs`.

## Initial endpoints

- `GET /health`
- `GET /api/restaurants?city=Bengaluru&cuisine=South%20Indian&min_rating=4.0`
- `GET /api/restaurants/R001`
- `GET /api/restaurants/R001/menu`
- Menu filters: `veg_type`, `jain_friendly`, `max_price`, `max_spice_level`.

`GET /api/restaurants` defaults to open restaurants only. Set `is_open=false` to inspect closed records, or `include_closed=true` to include both open and closed restaurants.

## Tests

From `backend/` run `pytest -q`. These tests validate the supplied fixture counts, stable IDs and foreign-key references. They do not replace PostgreSQL integration tests.

## Scope boundary

This milestone implements dataset-backed restaurant and menu reads. User auth, profiles, carts, orders, ETA calculation, confirmation IDs, MCP tools, agent, frontend and the M6 evaluation runner are subsequent milestones. No order-placement endpoint exists yet.
