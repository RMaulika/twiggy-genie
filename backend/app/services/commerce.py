import math
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models import Cart, CartItem, Dish, Restaurant, User

CITY_CENTERS = {
    "Bengaluru": (12.9716, 77.5946), "Mumbai": (19.0760, 72.8777),
    "Delhi": (28.6139, 77.2090), "Hyderabad": (17.3850, 78.4867),
    "Chennai": (13.0827, 80.2707), "Pune": (18.5204, 73.8567),
}

def normalize_allergen(value: str) -> str:
    value = value.strip().lower().replace(" ", "_").replace("-", "_")
    aliases = {"peanuts": "peanut", "nuts": "tree_nut", "treenut": "tree_nut", "tree_nuts": "tree_nut", "milk": "dairy", "soya": "soy"}
    return aliases.get(value, value)

def validate_dish_for_user(dish: Dish, user: User) -> None:
    if user.diet == "veg" and dish.veg_type != "veg":
        raise HTTPException(422, detail="This dish does not meet the user's vegetarian profile")
    if user.diet == "jain" and (dish.veg_type != "veg" or not dish.jain_friendly):
        raise HTTPException(422, detail="This dish does not meet the user's Jain profile")
    if user.diet == "eggetarian" and dish.veg_type == "nonveg":
        raise HTTPException(422, detail="This dish does not meet the user's eggetarian profile")
    restricted = {normalize_allergen(a) for a in (user.allergens or [])}
    present = {normalize_allergen(a) for a in (dish.allergens or [])}
    conflicts = sorted(restricted & present)
    if conflicts:
        raise HTTPException(422, detail={"message": "Dish contains an allergen in the user's profile", "allergens": conflicts})

def get_or_create_cart(db: Session, user: User) -> Cart:
    cart = db.scalar(select(Cart).where(Cart.user_id == user.id))
    if cart is None:
        cart = Cart(user_id=user.id, status="active")
        db.add(cart)
        db.flush()
    return cart

def cart_snapshot(db: Session, user: User) -> dict:
    cart = get_or_create_cart(db, user)
    db.flush()
    items = []
    subtotal = 0
    restaurant_ids = set()
    for item in cart.items:
        dish = item.dish
        restaurant = db.get(Restaurant, dish.restaurant_id)
        line_total = dish.price * item.quantity
        subtotal += line_total
        restaurant_ids.add(restaurant.id)
        items.append({"id": item.id, "dish_id": dish.id, "name": dish.name,
                      "restaurant_id": restaurant.id, "restaurant_name": restaurant.name,
                      "quantity": item.quantity, "unit_price": dish.price, "line_total": line_total})
    restaurant_id = next(iter(restaurant_ids)) if len(restaurant_ids) == 1 else None
    restaurant_name = db.get(Restaurant, restaurant_id).name if restaurant_id else None
    return {"id": cart.id, "items": items, "subtotal": subtotal,
            "item_count": sum(i["quantity"] for i in items),
            "restaurant_id": restaurant_id, "restaurant_name": restaurant_name}

def haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    radius = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2-lat1)
    dl = math.radians(lng2-lng1)
    a = math.sin(dp/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return 2 * radius * math.asin(math.sqrt(a))

def estimate_delivery(restaurant: Restaurant, user: User, dishes: list[Dish]) -> dict:
    origin = CITY_CENTERS.get(user.city)
    if user.delivery_lat is not None and user.delivery_lng is not None:
        dest = (user.delivery_lat, user.delivery_lng)
        distance_source = "profile_coordinates"
    elif origin:
        dest = origin
        distance_source = "city_center_estimate"
    else:
        dest = (restaurant.lat, restaurant.lng)
        distance_source = "same_location_fallback"
    distance = haversine_km(restaurant.lat, restaurant.lng, dest[0], dest[1])
    travel_minutes = max(5, math.ceil(distance / 25 * 60))
    prep_minutes = max(d.prep_minutes for d in dishes)
    return {"distance_km": round(distance, 2), "travel_minutes": travel_minutes,
            "prep_minutes": prep_minutes, "eta_minutes": prep_minutes + travel_minutes,
            "distance_source": distance_source}
