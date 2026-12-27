
import json
from pathlib import Path

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert

from app.db.session import SessionLocal
from app.models import Restaurant, Dish

# Dataset is stored in the project-root dataset folder.
DATA_DIR = Path(__file__).resolve().parent.parent / "dataset"

with open(DATA_DIR / "restaurants.json", encoding="utf-8") as f:
    restaurants = json.load(f)

with open(DATA_DIR / "dishes.json", encoding="utf-8") as f:
    dishes = json.load(f)

# Validate dataset relationships before touching the database.
restaurant_ids = {r["id"] for r in restaurants}

if len(restaurant_ids) != len(restaurants):
    raise ValueError("Duplicate restaurant IDs found.")

if any(d["restaurant_id"] not in restaurant_ids for d in dishes):
    raise ValueError("A dish references a missing restaurant.")

if len({d["id"] for d in dishes}) != len(dishes):
    raise ValueError("Duplicate dish IDs found.")

def insert_batches(db, model, records, batch_size=500):
    inserted = 0

    for start in range(0, len(records), batch_size):
        batch = records[start:start + batch_size]

        statement = (
            insert(model)
            .values(batch)
            .on_conflict_do_nothing(index_elements=["id"])
	        .returning(model.id)
        )

        result = db.execute(statement)
        inserted += len(result.scalars().all())

    return inserted

# Both imports run in one transaction.
# If anything fails, the transaction rolls back.
with SessionLocal() as db:
    with db.begin():
        restaurant_inserted = insert_batches(
            db, Restaurant, restaurants
        )

        dish_inserted = insert_batches(
            db, Dish, dishes
        )

        restaurant_total = db.scalar(
            select(func.count()).select_from(Restaurant)
        )

        dish_total = db.scalar(
            select(func.count()).select_from(Dish)
        )

    print("Import completed successfully.")
    print("Restaurants inserted:", restaurant_inserted)
    print("Dishes inserted:", dish_inserted)
    print("Total restaurants in database:", restaurant_total)
    print("Total dishes in database:", dish_total)
