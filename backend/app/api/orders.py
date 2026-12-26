import uuid
import os
import hmac
from fastapi import Header
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload
from app.db.session import get_db
from app.models import Cart, CartItem, Dish, Order, OrderItem, Restaurant, User
from app.schemas.commerce import OrderCreateIn, OrderOut
from app.security.auth import get_current_user
from app.services.commerce import cart_snapshot, estimate_delivery, validate_dish_for_user

router = APIRouter(prefix="/api/orders", tags=["orders and delivery"])
STATUSES = ["PLACED", "ACCEPTED", "PREPARING", "OUT_FOR_DELIVERY", "DELIVERED"]
def require_mcp_order_service(
    service_secret: str | None = Header(
        default=None,
        alias="X-MCP-Order-Service",
    ),
):
    expected = os.getenv("MCP_ORDER_SERVICE_SECRET", "")

    if not expected:
        raise HTTPException(
            status_code=503,
            detail="Order service authorization is not configured",
        )

    if not service_secret or not hmac.compare_digest(
        service_secret,
        expected,
    ):
        raise HTTPException(
            status_code=403,
            detail="Order creation is restricted to the authorized order service",
        )

def _order_out(order: Order):
    return {"public_id": order.public_id, "status": order.status, "restaurant_id": order.restaurant_id,
            "restaurant_name": order.restaurant.name, "delivery_address": order.delivery_address,
            "subtotal": order.subtotal, "delivery_fee": order.delivery_fee, "total": order.total,
            "eta_minutes": order.eta_minutes,
            "items": [{"dish_id": i.dish_id, "dish_name": i.dish_name, "unit_price": i.unit_price, "quantity": i.quantity} for i in order.items],
            "status_history": order.status_history or []}

@router.get("/preview")
def preview_order(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    cart = cart_snapshot(db, user)
    if not cart["items"]: raise HTTPException(400, "Your cart is empty")
    if not cart["restaurant_id"]: raise HTTPException(409, "Cart must contain items from one restaurant")
    restaurant = db.get(Restaurant, cart["restaurant_id"])
    if not restaurant.is_open: raise HTTPException(409, "This restaurant is currently closed")
    dishes = [db.get(Dish, item["dish_id"]) for item in cart["items"]]
    for dish in dishes: validate_dish_for_user(dish, user)
    eta = estimate_delivery(restaurant, user, dishes)
    delivery_fee = 30
    total = cart["subtotal"] + delivery_fee
    return {"cart": cart, "restaurant": {"id": restaurant.id, "name": restaurant.name},
            "delivery_address": user.address, "delivery_fee": delivery_fee,
            "total": total, "default_budget": user.default_budget,
            "within_default_budget": total <= user.default_budget,
            "high_value_confirmation_required": total > 2000, "delivery": eta}

@router.post("", response_model=OrderOut, status_code=201)
def create_order(payload: OrderCreateIn, db: Session = Depends(get_db), user: User = Depends(get_current_user), _: None = Depends(require_mcp_order_service), ):
    cart = db.scalar(select(Cart).options(selectinload(Cart.items).selectinload(CartItem.dish)).where(Cart.user_id == user.id))
    if cart is None or not cart.items: raise HTTPException(400, "Your cart is empty")
    dishes = [item.dish for item in cart.items]
    restaurant_ids = {d.restaurant_id for d in dishes}
    if len(restaurant_ids) != 1: raise HTTPException(409, "Cart must contain items from one restaurant")
    restaurant = db.get(Restaurant, next(iter(restaurant_ids)))
    if not restaurant.is_open: raise HTTPException(409, "This restaurant is currently closed")
    if restaurant.city.casefold() != user.city.casefold(): raise HTTPException(422, "Restaurant is not in the user's delivery city")
    for dish in dishes: validate_dish_for_user(dish, user)
    subtotal = sum(item.dish.price * item.quantity for item in cart.items)
    delivery_fee = 30
    total = subtotal + delivery_fee
    if total > 2000 and not payload.confirm_high_value:
        raise HTTPException(409, detail={"code": "HIGH_VALUE_CONFIRMATION_REQUIRED", "message": "Order exceeds ₹2,000. Ask the user to confirm this higher-value order before proceeding.", "total": total})
    address = (payload.address or user.address or "").strip()
    if len(address) < 5: raise HTTPException(422, "A valid delivery address is required")
    eta = estimate_delivery(restaurant, user, dishes)
    now = datetime.now(timezone.utc).isoformat() + "Z"
    order = Order(public_id="TWG-" + uuid.uuid4().hex[:12].upper(), user_id=user.id,
                  restaurant_id=restaurant.id, status="PLACED", delivery_address=address,
                  subtotal=subtotal, delivery_fee=delivery_fee, total=total,
                  eta_minutes=eta["eta_minutes"], status_history=[{"status":"PLACED", "at":now}])
    db.add(order); db.flush()
    for item in cart.items:
        db.add(OrderItem(order_id=order.id, dish_id=item.dish.id, dish_name=item.dish.name,
                         unit_price=item.dish.price, quantity=item.quantity))
    for item in list(cart.items): db.delete(item)
    db.commit()
    order = db.scalar(select(Order).options(selectinload(Order.restaurant), selectinload(Order.items)).where(Order.id == order.id))
    return _order_out(order)

@router.get("")
def list_orders(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    orders = db.scalars(select(Order).options(selectinload(Order.restaurant), selectinload(Order.items)).where(Order.user_id == user.id).order_by(Order.created_at.desc())).all()
    return [_order_out(o) for o in orders]

@router.get("/{public_id}", response_model=OrderOut)
def get_order(public_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    order = db.scalar(select(Order).options(selectinload(Order.restaurant), selectinload(Order.items)).where(Order.public_id == public_id, Order.user_id == user.id))
    if order is None: raise HTTPException(404, "Order not found")
    return _order_out(order)

@router.post("/{public_id}/simulate", response_model=OrderOut)
def simulate_order_status(public_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    order = db.scalar(select(Order).options(selectinload(Order.restaurant), selectinload(Order.items)).where(Order.public_id == public_id, Order.user_id == user.id))
    if order is None: raise HTTPException(404, "Order not found")
    if order.status not in STATUSES:
        return _order_out(order)
    current_index = STATUSES.index(order.status)
    if current_index < len(STATUSES) - 1:
        order.status = STATUSES[current_index + 1]
        history = list(order.status_history or [])
        history.append({"status": order.status, "at": datetime.now(timezone.utc).isoformat() + "Z"})
        order.status_history = history
        db.commit(); db.refresh(order)
    return _order_out(order)

@router.post("/{public_id}/cancel", response_model=OrderOut)
def cancel_order(public_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    order = db.scalar(select(Order).options(selectinload(Order.restaurant), selectinload(Order.items)).where(Order.public_id == public_id, Order.user_id == user.id))
    if order is None: raise HTTPException(404, "Order not found")
    if order.status not in ("PLACED", "ACCEPTED"):
        raise HTTPException(409, "Order can no longer be cancelled at this stage")
    order.status = "CANCELLED"
    history = list(order.status_history or []); history.append({"status":"CANCELLED", "at":datetime.now(timezone.utc).isoformat()+"Z"})
    order.status_history = history
    db.commit(); db.refresh(order)
    return _order_out(order)
