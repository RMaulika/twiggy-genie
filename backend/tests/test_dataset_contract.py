import json
from pathlib import Path

DATASET = Path(__file__).resolve().parents[2] / "dataset"

def test_seed_dataset_counts_and_ids():
    restaurants = json.loads((DATASET / "restaurants.json").read_text())
    dishes = json.loads((DATASET / "dishes.json").read_text())
    intents = json.loads((DATASET / "intents.json").read_text())
    assert len(restaurants) == 120
    assert len(dishes) == 3000
    assert len(intents) == 40
    assert restaurants[0]["id"] == "R001"
    assert dishes[0]["id"] == "D0001"
    assert len({r["id"] for r in restaurants}) == 120
    assert len({d["id"] for d in dishes}) == 3000

def test_every_dish_has_a_valid_restaurant():
    restaurants = json.loads((DATASET / "restaurants.json").read_text())
    dishes = json.loads((DATASET / "dishes.json").read_text())
    restaurant_ids = {r["id"] for r in restaurants}
    assert all(d["restaurant_id"] in restaurant_ids for d in dishes)

def test_closed_restaurant_count():
    restaurants = json.loads((DATASET / "restaurants.json").read_text())
    assert sum(not r["is_open"] for r in restaurants) == 9
