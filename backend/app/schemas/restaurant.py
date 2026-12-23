from pydantic import BaseModel, ConfigDict, Field

class RestaurantOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    name: str
    city: str
    cuisine: str
    description: str
    lat: float
    lng: float
    rating: float
    open_hours: str
    is_open: bool
    price_band: int

class DishOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    restaurant_id: str
    name: str
    veg_type: str
    jain_friendly: bool
    spice_level: int
    allergens: list[str]
    price: int
    prep_minutes: int
    rating: float

class RestaurantSearchOut(BaseModel):
    items: list[RestaurantOut]
    count: int

class MenuOut(BaseModel):
    restaurant: RestaurantOut
    dishes: list[DishOut]
    count: int
