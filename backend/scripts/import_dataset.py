"""Idempotently import the supplied Twiggy Genie JSON dataset into PostgreSQL."""
import json
import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db.base import Base
from app.models import Dish, Restaurant

# Load environment variables from backend/.env
load_dotenv(Path(__file__).resolve().parents[1] / ".env")

ROOT = Path(__file__).resolve().parents[2]
DATASET_DIR = Path(os.getenv("DATASET_DIR", ROOT / "dataset"))
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://twiggy:your_password@localhost:5433/twiggy_genie",
)


def load_json(filename: str):
    with (DATASET_DIR / filename).open(encoding="utf-8") as file:
        return json.load(file)


def upsert_by_id(session: Session, model, records: list[dict]) -> int:
    for record in records:
        existing = session.get(model, record["id"])
        if existing is None:
            session.add(model(**record))
        else:
            for key, value in record.items():
                setattr(existing, key, value)
    return len(records)


def main():
    restaurants = load_json("restaurants.json")
    dishes = load_json("dishes.json")
    intents = load_json("intents.json")

    # Validate dataset references before touching the database.
    restaurant_ids = {r["id"] for r in restaurants}
    missing_restaurants = sorted({d["restaurant_id"] for d in dishes} - restaurant_ids)
    if missing_restaurants:
        raise ValueError(f"Dishes reference unknown restaurants: {missing_restaurants[:10]}")
    if len(restaurant_ids) != len(restaurants):
        raise ValueError("Duplicate restaurant IDs found")
    dish_ids = [d["id"] for d in dishes]
    if len(set(dish_ids)) != len(dish_ids):
        raise ValueError("Duplicate dish IDs found")

    engine = create_engine(DATABASE_URL, pool_pre_ping=True)
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        try:
            restaurant_count = upsert_by_id(session, Restaurant, restaurants)
            session.flush()
            dish_count = upsert_by_id(session, Dish, dishes)
            session.commit()
        except Exception:
            session.rollback()
            raise

    print("Dataset import complete")
    print(f"Restaurants processed: {restaurant_count}")
    print(f"Dishes processed: {dish_count}")
    print(f"Sample intents available: {len(intents)} (kept as evaluation fixtures)")
    print(f"Closed restaurants: {sum(not r['is_open'] for r in restaurants)}")

if __name__ == "__main__":
    main()
