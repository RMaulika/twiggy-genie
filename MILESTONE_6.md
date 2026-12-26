# Milestone 6 — Evaluation, Safety & Reliability

M6 adds a repeatable evaluation inventory and a deterministic order-approval unit-test suite.
It does not certify live LLM quality or production security by itself.

## Included
- All 40 official challenge intents are retained in `dataset/intents.json`.
- 25 additional regression scenarios in `agent-service/evaluation/additional_25_cases.json`.
- Inventory validator that checks both suites and reports coverage counts.
- Centralized conservative approval policy in `agent-service/app/approval.py`.
- Unit tests for affirmative, negative, ambiguous, and preview-dependent approval.
- Security/reliability test plan in `docs/M6_SECURITY_TEST_PLAN.md`.
- Results template in `agent-service/evaluation/RESULTS_TEMPLATE.md`.

## Setup and run

From the project root in PowerShell:

```powershell
cd agent-service
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-dev.txt
$env:PYTHONPATH = "."
python -m pytest -q
python evaluation/run_evaluation.py
```

Run backend tests separately:

```powershell
cd ..\backend
pip install -r requirements.txt
pip install pytest
$env:PYTHONPATH = "."
python -m pytest -q
```

## Full-stack manual evaluation

Start PostgreSQL → backend → MCP server → agent service → frontend.
Create two distinct accounts and execute every case in the security plan. Record evidence:
request, expected result, actual result, pass/fail, screenshot/log reference.

Do not mark an LLM scenario as passed merely because the inventory script runs.
The inventory script validates test data only; the behavioral tests validate the approval helper only.
