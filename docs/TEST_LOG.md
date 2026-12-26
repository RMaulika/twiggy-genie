# Test log

These are checks executed while assembling the M7 ZIP in the build environment on 2026-12-26. They are not a substitute for running the same commands in your own checkout/target deployment.

| Date | Command / scenario | Environment | Result | Evidence / notes |
|---|---|---|---|---|
| 2026-12-26 | `python scripts/preflight.py` | Build container | PASS | All 8 required MCP tool names, 11 docs/env files, Python syntax and JSON fixtures validated. Git history scan unavailable because this is an extracted ZIP without `.git`. |
| 2026-12-26 | `python -m pytest -q` in `agent-service/` | Build container | PASS | 22 tests passed. Includes approval helper cases and agent source/gate checks. |
| 2026-12-26 | `python agent-service/evaluation/run_evaluation.py` | Build container | PASS (inventory only) | 40 official intents + 25 additional scenarios = 65 catalogued. Behavioral/model evaluation explicitly NOT RUN. |
| 2026-12-26 | `python -m pytest -q` in `backend/` | Build container | BLOCKED | Test collection failed because `psycopg` is not installed in this build container. Install `backend/requirements.txt` and run against PostgreSQL. |
| 2026-12-26 | `npm install --ignore-scripts --no-audit --no-fund && npm run build` | Node 22 build container | NOT COMPLETED | Dependency installation timed out; no frontend build result is claimed. |
| Not run | Docker Compose smoke test | Docker host required | NOT RUN | Requires Docker Engine and `.env` values. |
| Not run | 40 official intents + 25 additional scenarios | Live stack required | NOT RUN | M6 inventory validator checks catalog structure only; it is not a behavioral evaluation. |
| Not run | Incognito live URL test | Public deployment required | NOT RUN | No hosted URL supplied or created by this ZIP. |

## Local checkout verification - 2026-12-27

| Date | Command / scenario | Environment | Result | Evidence / notes |
|---|---|---|---|---|
| 2026-12-27 | `python -m pytest tests/ -v` in `agent-service/` | Windows local checkout, project `.venv` | PASS | 14 tests passed, exit code 0. |
| 2026-12-27 | `python -m unittest discover -s tests -v` in `mcp-server/` | Windows local checkout | PASS | 7 order-safety tests passed, exit code 0. Includes concurrent confirmation and backend-failure consumption cases. |
| 2026-12-27 | `pytest` in `backend/` | Windows local checkout, isolated `twiggy_genie_test` database | PASS | 14 tests passed, exit code 0; 2 dependency deprecation warnings. Development database was not used for destructive test setup. |
| 2026-12-27 | `python scripts/preflight.py` | Windows local checkout | PASS | Static preflight passed. This does not establish deployment, live integration, or historical Git secret-scan success. |
