"""Validate the supplied intent suite and M6 safety suite; no LLM calls are made.

Usage from agent-service:
    python evaluation/run_evaluation.py
This is a dataset/coverage validator, not a claim that the model passed behavioral tests.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATASET = HERE.parents[1] / "dataset" / "intents.json"
EXTRA = HERE / "additional_25_cases.json"

def load(path):
    with path.open(encoding="utf-8") as f:
        return json.load(f)

def main():
    intents, extra = load(DATASET), load(EXTRA)
    assert len(intents) == 40, f"Expected 40 official intents, found {len(intents)}"
    assert len(extra) == 25, f"Expected 25 M6 cases, found {len(extra)}"
    assert len({x["id"] for x in extra}) == 25, "M6 case IDs must be unique"
    required = {"id", "profile", "text", "expect"}
    for row in intents:
        assert required.issubset(row), f"Malformed official intent: {row}"
    for row in extra:
        assert {"id", "name", "input", "expected_behavior"}.issubset(row), f"Malformed M6 case: {row}"
    print("Twiggy Genie evaluation inventory")
    print(f"Official challenge intents: {len(intents)}")
    print(f"Additional M6 safety/regression cases: {len(extra)}")
    print(f"Total scenarios catalogued: {len(intents) + len(extra)}")
    print("Inventory validation: PASS")
    print("Behavioral/model evaluation: NOT RUN (requires live services and manual/automated oracle checks).")

if __name__ == "__main__":
    main()
