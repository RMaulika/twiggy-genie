from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models import Dish, Restaurant
from app.schemas.restaurant import DishOut, MenuOut, RestaurantOut, RestaurantSearchOut

router = APIRouter(prefix="/api", tags=["restaurants and menus"])

@router.get("/restaurants", response_model=RestaurantSearchOut)
def search_restaurants(
    city: str | None = None,
    cuisine: str | None = None,
    min_rating: float | None = Query(default=None, ge=0, le=5),
    is_open: bool | None = None,
    include_closed: bool = False,
    price_band_max: int | None = Query(default=None, ge=1, le=4),
    limit: int = Query(default=50, ge=1, le=120),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    stmt = select(Restaurant)
    if city:
        stmt = stmt.where(Restaurant.city.ilike(city.strip()))
    if cuisine:
        stmt = stmt.where(Restaurant.cuisine.ilike(cuisine.strip()))
    if min_rating is not None:
        stmt = stmt.where(Restaurant.rating >= min_rating)
    if is_open is not None:
        stmt = stmt.where(Restaurant.is_open.is_(is_open))
    elif not include_closed:
        stmt = stmt.where(Restaurant.is_open.is_(True))
    if price_band_max is not None:
        stmt = stmt.where(Restaurant.price_band <= price_band_max)
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    rows = db.scalars(stmt.order_by(Restaurant.id).offset(offset).limit(limit)).all()
    return RestaurantSearchOut(items=rows, count=total)

@router.get("/restaurants/{restaurant_id}", response_model=RestaurantOut)
def get_restaurant(restaurant_id: str, db: Session = Depends(get_db)):
    restaurant = db.get(Restaurant, restaurant_id)
    if restaurant is None:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    return restaurant

@router.get("/restaurants/{restaurant_id}/menu", response_model=MenuOut)
def get_menu(
    restaurant_id: str,
    veg_type: str | None = Query(default=None, pattern="^(veg|egg|nonveg)$"),
    jain_friendly: bool | None = None,
    max_price: int | None = Query(default=None, ge=0),
    max_spice_level: int | None = Query(default=None, ge=0, le=5),
    db: Session = Depends(get_db),
):
    restaurant = db.get(Restaurant, restaurant_id)
    if restaurant is None:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    stmt = select(Dish).where(Dish.restaurant_id == restaurant_id)
    if veg_type:
        stmt = stmt.where(Dish.veg_type == veg_type)
    if jain_friendly is not None:
        stmt = stmt.where(Dish.jain_friendly.is_(jain_friendly))
    if max_price is not None:
        stmt = stmt.where(Dish.price <= max_price)
    if max_spice_level is not None:
        stmt = stmt.where(Dish.spice_level <= max_spice_level)
    dishes = db.scalars(stmt.order_by(Dish.id)).all()
    return MenuOut(restaurant=restaurant, dishes=dishes, count=len(dishes))
