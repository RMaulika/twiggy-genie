import json
import os
from pathlib import Path

TEST_MCP_ORDER_SERVICE_SECRET = "twiggy-m6-integration-test-secret"
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.main import app
from app.db.base import Base
from app.db.session import engine
from app.models import Restaurant, Dish, User, Cart, CartItem, Order, OrderItem

DATASET = Path(__file__).resolve().parents[2] / "dataset"

@pytest.fixture(scope="module")
def client():
    if engine.url.database != "twiggy_genie_test":
        raise RuntimeError(
            "Integration tests require the isolated twiggy_genie_test database. "
            "Refusing to run destructive test setup against another database."
        )
    previous_secret = os.environ.get("MCP_ORDER_SERVICE_SECRET")
    os.environ["MCP_ORDER_SERVICE_SECRET"] = TEST_MCP_ORDER_SERVICE_SECRET

    try:
        Base.metadata.drop_all(engine)
        Base.metadata.create_all(engine)
        restaurants = json.loads((DATASET / "restaurants.json").read_text())
        dishes = json.loads((DATASET / "dishes.json").read_text())
        with Session(engine) as db:
            db.add_all([Restaurant(**r) for r in restaurants])
            db.flush()
            db.add_all([Dish(**d) for d in dishes])
            db.commit()
        with TestClient(app) as test_client:
            yield test_client
    finally:
        Base.metadata.drop_all(engine)
        if previous_secret is None:
            os.environ.pop("MCP_ORDER_SERVICE_SECRET", None)
        else:
            os.environ["MCP_ORDER_SERVICE_SECRET"] = previous_secret

def get_token(client, diet="veg", allergens=None, city="Bengaluru", budget=500):
    response = client.post("/api/eval/token", json={"diet":diet, "allergens":allergens or [], "city":city, "budget":budget})
    assert response.status_code == 200
    assert set(response.json()) == {"token"}
    return response.json()["token"]

def test_eval_token_profile_cart_and_order_isolation(client):
    token = get_token(client)
    headers = {"Authorization": f"Bearer {token}"}
    profile = client.get("/api/me", headers=headers)
    assert profile.status_code == 200
    assert profile.json()["diet"] == "veg"
    added = client.post("/api/cart/items", headers=headers, json={"dish_id":"D0001", "quantity":1})
    assert added.status_code == 200, added.text
    assert added.json()["subtotal"] > 0
    preview = client.get("/api/orders/preview", headers=headers)
    assert preview.status_code == 200
    assert preview.json()["total"] == preview.json()["cart"]["subtotal"] + 30
    # A normal user request must not be allowed to create an order directly.
    unauthorized = client.post("/api/orders", headers=headers, json={})
    assert unauthorized.status_code == 403

    # Simulate the trusted MCP order-service request.
    service_headers = {
        **headers,
        "X-MCP-Order-Service": TEST_MCP_ORDER_SERVICE_SECRET,
    }
    placed = client.post("/api/orders", headers=service_headers, json={})
    assert placed.status_code == 201, placed.text
    order_id = placed.json()["public_id"]
    assert placed.json()["status"] == "PLACED"
    # A second user's token must not expose the first user's order.
    other_headers = {"Authorization": f"Bearer {get_token(client)}"}
    assert client.get(f"/api/orders/{order_id}", headers=other_headers).status_code == 404
    # Only the owning user can advance their order through the simulator.
    advanced = client.post(f"/api/orders/{order_id}/simulate", headers=headers)
    assert advanced.status_code == 200
    assert advanced.json()["status"] == "ACCEPTED"

def test_allergen_and_jain_constraints_are_enforced_on_cart(client):
    peanut_token = get_token(client, allergens=["peanut"])
    peanut_headers = {"Authorization": f"Bearer {peanut_token}"}
    # Locate an open Bengaluru vegetarian dish tagged with peanut in the real fixture.
    dishes = json.loads((DATASET / "dishes.json").read_text())
    restaurants = {r["id"]:r for r in json.loads((DATASET / "restaurants.json").read_text())}
    peanut_dish = next(d for d in dishes if "peanut" in d["allergens"] and d["veg_type"] == "veg" and restaurants[d["restaurant_id"]]["city"] == "Bengaluru" and restaurants[d["restaurant_id"]]["is_open"])
    rejected = client.post("/api/cart/items", headers=peanut_headers, json={"dish_id":peanut_dish["id"], "quantity":1})
    assert rejected.status_code == 422
    jain_token = get_token(client, diet="jain")
    jain_headers = {"Authorization": f"Bearer {jain_token}"}
    non_jain = next(d for d in dishes if d["veg_type"] == "veg" and not d["jain_friendly"] and restaurants[d["restaurant_id"]]["city"] == "Bengaluru" and restaurants[d["restaurant_id"]]["is_open"])
    rejected_jain = client.post("/api/cart/items", headers=jain_headers, json={"dish_id":non_jain["id"], "quantity":1})
    assert rejected_jain.status_code == 422

def test_high_value_order_requires_explicit_second_confirmation(client):
    token = get_token(client, budget=5000)
    headers = {"Authorization": f"Bearer {token}"}
    added = client.post("/api/cart/items", headers=headers, json={"dish_id":"D0001", "quantity":7})
    assert added.status_code == 200
    service_headers = {
        **headers,
        "X-MCP-Order-Service": TEST_MCP_ORDER_SERVICE_SECRET,
    }
    first_attempt = client.post("/api/orders", headers=service_headers, json={})
    assert first_attempt.status_code == 409
    assert first_attempt.json()["detail"]["code"] == "HIGH_VALUE_CONFIRMATION_REQUIRED"
    confirmed = client.post(
        "/api/orders",
        headers=service_headers,
        json={"confirm_high_value": True},
    )
    assert confirmed.status_code == 201

def test_signup_login_and_profile_update(client):
    signup = client.post("/api/auth/signup", json={
        "email":"milestone2@example.com", "password":"secure-password-123",
        "full_name":"Twiggy Tester", "address":"22 Example Road, Bengaluru",
        "city":"Bengaluru", "diet":"eggetarian", "allergens":["soy"], "default_budget":750
    })
    assert signup.status_code == 201, signup.text
    token = signup.json()["access_token"]
    headers = {"Authorization":f"Bearer {token}"}
    updated = client.patch("/api/me", headers=headers, json={"default_budget":900, "diet":"veg"})
    assert updated.status_code == 200, updated.text
    assert updated.json()["default_budget"] == 900
    assert updated.json()["diet"] == "veg"
    login = client.post("/api/auth/login", json={"email":"milestone2@example.com", "password":"secure-password-123"})
    assert login.status_code == 200, login.text
    assert login.json()["user"]["email"] == "milestone2@example.com"

def test_closed_and_cross_city_restaurants_cannot_be_added(client):
    dishes = json.loads((DATASET / "dishes.json").read_text())
    restaurants = {r["id"]:r for r in json.loads((DATASET / "restaurants.json").read_text())}
    closed_dish = next(d for d in dishes if restaurants[d["restaurant_id"]]["city"] == "Bengaluru" and not restaurants[d["restaurant_id"]]["is_open"])
    token = get_token(client)
    headers = {"Authorization":f"Bearer {token}"}
    closed = client.post("/api/cart/items", headers=headers, json={"dish_id":closed_dish["id"], "quantity":1})
    assert closed.status_code == 409
    mumbai_dish = next(d for d in dishes if restaurants[d["restaurant_id"]]["city"] == "Mumbai" and restaurants[d["restaurant_id"]]["is_open"] and d["veg_type"] == "veg")
    cross_city = client.post("/api/cart/items", headers=headers, json={"dish_id":mumbai_dish["id"], "quantity":1})
    assert cross_city.status_code == 422

def test_cancel_allowed_only_before_preparation(client):
    token = get_token(client)
    headers = {"Authorization":f"Bearer {token}"}
    assert client.post("/api/cart/items", headers=headers, json={"dish_id":"D0001", "quantity":1}).status_code == 200
    service_headers = {
        **headers,
        "X-MCP-Order-Service": TEST_MCP_ORDER_SERVICE_SECRET,
    }
    placed = client.post("/api/orders", headers=service_headers, json={})
    assert placed.status_code == 201
    public_id = placed.json()["public_id"]
    cancelled = client.post(f"/api/orders/{public_id}/cancel", headers=headers)
    assert cancelled.status_code == 200
    assert cancelled.json()["status"] == "CANCELLED"
    again = client.post(f"/api/orders/{public_id}/simulate", headers=headers)
    assert again.status_code == 200
    assert again.json()["status"] == "CANCELLED"
