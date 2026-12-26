from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User
from app.services.auth_dependencies import get_current_user
from app.schemas.commerce import CartItemAddRequest, CartItemUpdateRequest, PlaceOrderRequest
from app.services import commerce

router = APIRouter(prefix="/api", tags=["Commerce"])

@router.get("/restaurants")
def restaurants(city: str | None = None, cuisine: str | None = None,
    min_rating: float | None = Query(default=None, ge=0, le=5),
    max_price_band: int | None = Query(default=None, ge=1, le=5),
    open_only: bool = True, diet_compatible: bool = True,
    max_eta_minutes: int | None = Query(default=None, ge=1, le=240),
    db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return {"restaurants": commerce.search_restaurants(db,user,city,cuisine,min_rating,
        max_price_band,open_only,diet_compatible,max_eta_minutes)}

@router.get("/restaurants/{restaurant_id}/menu")
def menu(restaurant_id: str, db: Session = Depends(get_db),
         user: User = Depends(get_current_user)):
    return commerce.get_menu(db,user,restaurant_id)

@router.get("/cart")
def cart(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return commerce.view_cart(db,user)

@router.post("/cart/items")
def add_item(payload: CartItemAddRequest, db: Session = Depends(get_db),
             user: User = Depends(get_current_user)):
    return commerce.add_to_cart(db,user,payload.dish_id,payload.quantity)

@router.patch("/cart/items/{item_id}")
def update_item(item_id: int, payload: CartItemUpdateRequest,
                db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return commerce.update_cart_item(db,user,item_id,payload.quantity)

@router.delete("/cart/items/{item_id}")
def delete_item(item_id: int, db: Session = Depends(get_db),
                user: User = Depends(get_current_user)):
    return commerce.remove_cart_item(db,user,item_id)

@router.delete("/cart")
def empty_cart(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return commerce.clear_cart(db,user)

@router.post("/orders/preview")
def preview(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return commerce.preview_order(db,user)

@router.post("/orders")
def place(payload: PlaceOrderRequest, db: Session = Depends(get_db),
          user: User = Depends(get_current_user)):
    return commerce.place_order(db,user,payload.confirmation_id)

@router.get("/orders")
def history(limit: int = Query(default=50, ge=1, le=100),
            db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return {"orders": commerce.list_orders(db,user,limit)}

@router.get("/orders/{order_id}")
def track(order_id: int, db: Session = Depends(get_db),
          user: User = Depends(get_current_user)):
    return commerce.track_order(db,user,order_id)

@router.post("/orders/{order_id}/cancel")
def cancel(order_id: int, db: Session = Depends(get_db),
           user: User = Depends(get_current_user)):
    return commerce.cancel_order(db,user,order_id)
