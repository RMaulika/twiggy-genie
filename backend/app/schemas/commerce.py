from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator
from typing import Literal

Diet = Literal["veg", "jain", "eggetarian", "nonveg"]

class SignupIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    full_name: str = Field(min_length=1, max_length=160)
    address: str = Field(min_length=5, max_length=500)
    city: str = Field(min_length=2, max_length=80)
    diet: Diet = "veg"
    allergens: list[str] = Field(default_factory=list)
    default_budget: int = Field(default=500, ge=1, le=100000)

class LoginIn(BaseModel):
    email: EmailStr
    password: str

class EvalTokenIn(BaseModel):
    diet: Diet
    allergens: list[str] = Field(default_factory=list)
    city: str = Field(min_length=2, max_length=80)
    budget: int = Field(default=500, ge=1, le=100000)

class ProfileUpdate(BaseModel):
    full_name: str | None = Field(default=None, max_length=160)
    address: str | None = Field(default=None, max_length=500)
    city: str | None = Field(default=None, min_length=2, max_length=80)
    diet: Diet | None = None
    allergens: list[str] | None = None
    default_budget: int | None = Field(default=None, ge=1, le=100000)
    delivery_lat: float | None = Field(default=None, ge=-90, le=90)
    delivery_lng: float | None = Field(default=None, ge=-180, le=180)

class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: str | None
    full_name: str | None
    address: str | None
    city: str
    diet: str
    allergens: list[str]
    default_budget: int

class AuthOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut

class AddCartItemIn(BaseModel):
    dish_id: str
    quantity: int = Field(default=1, ge=1, le=30)

class UpdateCartItemIn(BaseModel):
    quantity: int = Field(ge=0, le=30)

class CartItemOut(BaseModel):
    id: int
    dish_id: str
    name: str
    restaurant_id: str
    restaurant_name: str
    quantity: int
    unit_price: int
    line_total: int

class CartOut(BaseModel):
    id: int
    items: list[CartItemOut]
    subtotal: int
    item_count: int
    restaurant_id: str | None
    restaurant_name: str | None

class OrderCreateIn(BaseModel):
    address: str | None = None
    confirm_high_value: bool = False

class OrderItemOut(BaseModel):
    dish_id: str
    dish_name: str
    unit_price: int
    quantity: int

class OrderOut(BaseModel):
    public_id: str
    status: str
    restaurant_id: str
    restaurant_name: str
    delivery_address: str
    subtotal: int
    delivery_fee: int
    total: int
    eta_minutes: int
    items: list[OrderItemOut]
    status_history: list[dict]
