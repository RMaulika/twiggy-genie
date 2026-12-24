from types import SimpleNamespace
import pytest
from fastapi import HTTPException
from app.security.auth import create_access_token, decode_access_token, hash_password, verify_password
from app.services.commerce import validate_dish_for_user, haversine_km

def test_password_hash_roundtrip():
    encoded = hash_password("correct-horse-battery")
    assert encoded != "correct-horse-battery"
    assert verify_password("correct-horse-battery", encoded)
    assert not verify_password("wrong-password", encoded)

def test_token_roundtrip():
    token = create_access_token(123)
    assert decode_access_token(token) == 123

def test_diet_and_allergen_guardrails():
    user = SimpleNamespace(diet="veg", allergens=["peanuts"])
    dish = SimpleNamespace(veg_type="veg", jain_friendly=False, allergens=["peanut"])
    with pytest.raises(HTTPException) as exc:
        validate_dish_for_user(dish, user)
    assert exc.value.status_code == 422
    assert "allergen" in str(exc.value.detail).lower()

def test_jain_guardrail():
    user = SimpleNamespace(diet="jain", allergens=[])
    dish = SimpleNamespace(veg_type="veg", jain_friendly=False, allergens=[])
    with pytest.raises(HTTPException):
        validate_dish_for_user(dish, user)

def test_haversine_zero_distance():
    assert haversine_km(12.0, 77.0, 12.0, 77.0) == 0
