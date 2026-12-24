from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models import CartItem, Dish, Restaurant, User
from app.schemas.commerce import AddCartItemIn, UpdateCartItemIn, CartOut
from app.security.auth import get_current_user
from app.services.commerce import get_or_create_cart, cart_snapshot, validate_dish_for_user

router = APIRouter(prefix="/api/cart", tags=["cart"])

@router.get("", response_model=CartOut)
def view_cart(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    result = cart_snapshot(db, user); db.commit(); return result

@router.post("/items", response_model=CartOut, status_code=200)
def add_item(payload: AddCartItemIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    dish = db.get(Dish, payload.dish_id)
    if dish is None: raise HTTPException(404, "Dish not found")
    validate_dish_for_user(dish, user)
    restaurant = db.get(Restaurant, dish.restaurant_id)
    if not restaurant.is_open: raise HTTPException(409, "This restaurant is currently closed")
    if restaurant.city.casefold() != user.city.casefold(): raise HTTPException(422, "Restaurant is not in the user's delivery city")
    cart = get_or_create_cart(db, user)
    existing_restaurant_ids = {row.dish.restaurant_id for row in cart.items}
    if existing_restaurant_ids and existing_restaurant_ids != {restaurant.id}:
        raise HTTPException(409, "A cart can contain items from only one restaurant. Clear the cart before switching restaurants.")
    item = db.scalar(select(CartItem).where(CartItem.cart_id == cart.id, CartItem.dish_id == dish.id))
    if item:
        item.quantity += payload.quantity
        if item.quantity > 30: raise HTTPException(422, "Maximum quantity per dish is 30")
    else:
        cart.items.append(CartItem(dish_id=dish.id, quantity=payload.quantity))
    db.flush(); result = cart_snapshot(db, user); db.commit(); return result

@router.patch("/items/{item_id}", response_model=CartOut)
def update_item(item_id: int, payload: UpdateCartItemIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    cart = get_or_create_cart(db, user)
    item = db.scalar(select(CartItem).where(CartItem.id == item_id, CartItem.cart_id == cart.id))
    if item is None: raise HTTPException(404, "Cart item not found")
    if payload.quantity == 0: db.delete(item)
    else: item.quantity = payload.quantity
    db.flush(); result = cart_snapshot(db, user); db.commit(); return result

@router.delete("/items/{item_id}", response_model=CartOut)
def remove_item(item_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    cart = get_or_create_cart(db, user)
    item = db.scalar(select(CartItem).where(CartItem.id == item_id, CartItem.cart_id == cart.id))
    if item is None: raise HTTPException(404, "Cart item not found")
    db.delete(item); db.flush(); result = cart_snapshot(db, user); db.commit(); return result

@router.delete("", response_model=CartOut)
def clear_cart(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    cart = get_or_create_cart(db, user)
    for item in list(cart.items): db.delete(item)
    db.flush(); result = cart_snapshot(db, user); db.commit(); return result
