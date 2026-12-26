import math
import secrets

from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models import (
    User, Restaurant, Dish, Cart, CartItem,
    Order, OrderItem, Confirmation
)


MAX_TOTAL = 2000.0

def ensure_delivery_city(u, restaurant):
    profile_city = (u.city or "").strip()
    restaurant_city = (restaurant.city or "").strip()

    if not profile_city:
        raise HTTPException(
            400,
            "Set your delivery city in your profile before ordering."
        )

    if profile_city.casefold() != restaurant_city.casefold():
        raise HTTPException(
            400,
            f"This restaurant is in {restaurant_city}, "
            f"but your saved delivery city is {profile_city}. "
            "Update your delivery address before ordering."
        )


CITY_CENTRES = {
    "bengaluru": (12.9716, 77.5946),
    "chennai": (13.0827, 80.2707),
    "delhi": (28.6139, 77.2090),
    "hyderabad": (17.3850, 78.4867),
    "mumbai": (19.0760, 72.8777),
    "pune": (18.5204, 73.8567)
}

STAGES = [
    ("PLACED", 0),
    ("ACCEPTED", 1),
    ("PREPARING", 2),
    ("OUT_FOR_DELIVERY", 4),
    ("DELIVERED", 7)
]


def allergens_of(d):
    v = d.allergens or []

    if isinstance(v, str):
        v = v.replace(",", ";").split(";")

    return {
        str(x).strip().lower()
        for x in v
        if str(x).strip()
    }


def profile_allergens(u):
    return {
        str(x).strip().lower()
        for x in (u.allergens or [])
    }


def diet_ok(u, d):
    diet = (u.diet or "").lower()
    kind = (d.veg_type or "").lower()

    if diet == "jain":
        return kind == "veg" and bool(d.jain_friendly)

    if diet == "veg":
        return kind == "veg"

    if diet == "eggetarian":
        return kind in {"veg", "egg"}

    if diet == "nonveg":
        return kind in {"veg", "egg", "nonveg"}

    return False


def safe_dishes(u, dishes):
    restricted = profile_allergens(u)

    return [
        d for d in dishes
        if diet_ok(u, d)
        and not (allergens_of(d) & restricted)
    ]


def is_open(r):
    if not r.is_open:
        return False

    hours = (r.open_hours or "").strip()

    if not hours or "-" not in hours:
        return True

    try:
        a, b = hours.split("-", 1)

        ah, am = map(int, a.split(":"))
        bh, bm = map(int, b.split(":"))

        now = datetime.now(ZoneInfo("Asia/Kolkata"))

        cur = now.hour * 60 + now.minute
        start = ah * 60 + am
        end = bh * 60 + bm

        return (
            start <= cur < end
            if start <= end
            else cur >= start or cur < end
        )

    except (ValueError, TypeError):
        return True


def eta(r, dishes):
    centre = CITY_CENTRES.get((r.city or "").lower())

    if centre and r.lat is not None and r.lng is not None:
        rad = 6371

        p1 = math.radians(centre[0])
        p2 = math.radians(r.lat)

        dp = math.radians(r.lat - centre[0])
        dl = math.radians(r.lng - centre[1])

        a = (
            math.sin(dp / 2) ** 2
            + math.cos(p1) * math.cos(p2)
            * math.sin(dl / 2) ** 2
        )

        km = 2 * rad * math.atan2(
            math.sqrt(a),
            math.sqrt(1 - a)
        )

        travel = 8 + math.ceil(km * 3)

        note = (
            "Approximate: restaurant-to-city-centre distance, "
            "not a live delivery route."
        )

    else:
        travel = 20

        note = (
            "Approximate city-level travel estimate; "
            "delivery coordinates are unavailable."
        )

    prep = max(
        [int(d.prep_minutes or 10) for d in dishes] or [10]
    )

    return prep + travel, note


def dish_json(d):
    return {
        "id": d.id,
        "restaurant_id": d.restaurant_id,
        "name": d.name,
        "veg_type": d.veg_type,
        "jain_friendly": bool(d.jain_friendly),
        "spice_level": d.spice_level,
        "allergens": sorted(allergens_of(d)),
        "price": float(d.price),
        "prep_minutes": d.prep_minutes,
        "rating": d.rating
    }


def restaurant_json(r):
    return {
        "id": r.id,
        "name": r.name,
        "city": r.city,
        "cuisine": r.cuisine,
        "description": r.description,
        "rating": r.rating,
        "is_open": is_open(r),
        "price_band": r.price_band
    }


def search_restaurants(
    db,
    u,
    city=None,
    cuisine=None,
    min_rating=None,
    max_price_band=None,
    open_only=True,
    diet_compatible=True,
    max_eta_minutes=None
):
    profile_city = (u.city or "").strip()

    if not profile_city:
        raise HTTPException(
            400,
            "Set your delivery city in your profile first."
        )

    if city and city.strip().casefold() != profile_city.casefold():
        raise HTTPException(
            400,
            f"Your saved delivery city is {profile_city}. "
            "Update your delivery address before searching another city."
        )

    q = db.query(Restaurant).filter(
        Restaurant.city.ilike(profile_city)
    )

    if cuisine:
        q = q.filter(
            Restaurant.cuisine.ilike(f"%{cuisine.strip()}%")
        )

    if min_rating is not None:
        q = q.filter(Restaurant.rating >= min_rating)

    if max_price_band is not None:
        q = q.filter(
            Restaurant.price_band <= max_price_band
        )

    out = []

    for r in q.order_by(Restaurant.rating.desc()).all():

        if open_only and not is_open(r):
            continue

        ds = db.query(Dish).filter(
            Dish.restaurant_id == r.id
        ).all()

        safe = safe_dishes(u, ds)

        if diet_compatible and not safe:
            continue

        minutes, note = eta(r, safe or ds)

        if (
            max_eta_minutes is not None
            and minutes > max_eta_minutes
        ):
            continue

        out.append({
            **restaurant_json(r),
            "estimated_eta_minutes": minutes,
            "eta_note": note
        })

    return out


def get_menu(db, u, rid):
    r = db.query(Restaurant).filter(
        Restaurant.id == rid
    ).first()

    if not r:
        raise HTTPException(404, "Restaurant not found")

    ensure_delivery_city(u, r)

    ds = db.query(Dish).filter(
        Dish.restaurant_id == rid
    ).order_by(Dish.name).all()

    safe = safe_dishes(u, ds)

    return {
        "restaurant": restaurant_json(r),
        "items": [dish_json(d) for d in safe],
        "excluded_count": len(ds) - len(safe),
        "message": (
            "Only dishes compatible with your saved "
            "diet and allergens are shown."
        )
    }


def active_cart(db, u):
    c = db.query(Cart).filter(
        Cart.user_id == u.id,
        Cart.status == "active"
    ).order_by(Cart.id.desc()).first()

    if not c:
        c = Cart(user_id=u.id, status="active")
        db.add(c)
        db.flush()

    return c


def cart_data(db, c):
    rows = (
        db.query(CartItem, Dish)
        .join(Dish, CartItem.dish_id == Dish.id)
        .filter(CartItem.cart_id == c.id)
        .all()
    )

    items = [
        {
            "id": i.id,
            "dish_id": i.dish_id,
            "dish_name": d.name,
            "quantity": i.quantity,
            "unit_price": float(i.unit_price),
            "line_total": round(
                float(i.unit_price) * i.quantity, 2
            )
        }
        for i, d in rows
    ]

    rid = rows[0][1].restaurant_id if rows else None

    r = (
        db.query(Restaurant).filter(
            Restaurant.id == rid
        ).first()
        if rid else None
    )

    return {
        "id": c.id,
        "restaurant_id": rid,
        "restaurant_name": r.name if r else None,
        "items": items,
        "subtotal": round(
            sum(x["line_total"] for x in items), 2
        ),
        "currency": "INR",
        "item_count": sum(
            x["quantity"] for x in items
        )
    }


def invalidate(db, cid):
    for x in db.query(Confirmation).filter(
        Confirmation.cart_id == cid,
        Confirmation.status == "pending"
    ).all():

        x.status = "invalidated"


def view_cart(db, u):
    c = active_cart(db, u)
    db.commit()

    return cart_data(db, c)


def add_to_cart(db, u, dish_id, quantity):
    d = db.query(Dish).filter(
        Dish.id == dish_id
    ).first()

    if not d:
        raise HTTPException(404, "Dish not found")

    if not diet_ok(u, d):
        raise HTTPException(
            400,
            "Dish does not match your dietary preference."
        )

    bad = allergens_of(d) & profile_allergens(u)

    if bad:
        raise HTTPException(
            400,
            "Dish contains restricted allergen(s): "
            + ", ".join(sorted(bad))
        )

    r = db.query(Restaurant).filter(
        Restaurant.id == d.restaurant_id
    ).first()

    if not r:
        raise HTTPException(404, "Restaurant not found")

    ensure_delivery_city(u, r)

    if not is_open(r):
        raise HTTPException(
            400,
            "Restaurant is currently closed."
        )

    c = active_cart(db, u)

    rows = db.query(CartItem).filter(
        CartItem.cart_id == c.id
    ).all()

    if rows:
        ids = {
            db.query(Dish.restaurant_id)
            .filter(Dish.id == x.dish_id)
            .scalar()
            for x in rows
        }

        if ids != {d.restaurant_id}:
            raise HTTPException(
                400,
                "A cart can contain items from only one restaurant."
            )

    item = db.query(CartItem).filter(
        CartItem.cart_id == c.id,
        CartItem.dish_id == d.id
    ).first()

    if item:
        item.quantity += quantity
    else:
        db.add(
            CartItem(
                cart_id=c.id,
                dish_id=d.id,
                quantity=quantity,
                unit_price=d.price
            )
        )

    invalidate(db, c.id)
    db.commit()

    result = cart_data(db, c)

    if result["subtotal"] > float(u.default_budget or 500):
        result["budget_warning"] = (
            f"Cart exceeds your saved budget of "
            f"₹{u.default_budget}."
        )

    if result["subtotal"] > MAX_TOTAL:
        result["high_value_warning"] = (
            "Cart total exceeds ₹2,000. "
            "Additional approval will be required before ordering."
        )

    return result


def update_cart_item(db, u, item_id, quantity):
    c = active_cart(db, u)

    i = db.query(CartItem).filter(
        CartItem.id == item_id,
        CartItem.cart_id == c.id
    ).first()

    if not i:
        raise HTTPException(404, "Cart item not found")

    i.quantity = quantity

    invalidate(db, c.id)
    db.commit()

    result = cart_data(db, c)

    if result["subtotal"] > MAX_TOTAL:
        result["high_value_warning"] = (
            "Cart total exceeds ₹2,000. "
            "Additional approval will be required before ordering."
        )

    return result


def remove_cart_item(db, u, item_id):
    c = active_cart(db, u)

    i = db.query(CartItem).filter(
        CartItem.id == item_id,
        CartItem.cart_id == c.id
    ).first()

    if not i:
        raise HTTPException(404, "Cart item not found")

    db.delete(i)

    invalidate(db, c.id)
    db.commit()

    return cart_data(db, c)


def clear_cart(db, u):
    c = active_cart(db, u)

    db.query(CartItem).filter(
        CartItem.cart_id == c.id
    ).delete()

    invalidate(db, c.id)
    db.commit()

    return cart_data(db, c)


def preview_order(db, u):
    c = active_cart(db, u)
    data = cart_data(db, c)

    if not data["items"]:
        raise HTTPException(400, "Your cart is empty.")

    r = db.query(Restaurant).filter(
        Restaurant.id == data["restaurant_id"]
    ).first()

    if not r:
        raise HTTPException(404, "Restaurant not found")

    ensure_delivery_city(u, r)

    if not is_open(r):
        raise HTTPException(
            400,
            "Restaurant is currently closed."
        )

    ds = db.query(Dish).filter(
        Dish.id.in_([
            x["dish_id"] for x in data["items"]
        ])
    ).all()

    if len(safe_dishes(u, ds)) != len(ds):
        raise HTTPException(
            400,
            "Cart contains a dish that violates "
            "your diet/allergen profile."
        )

    minutes, note = eta(r, ds)

    cid = secrets.token_urlsafe(32)

    expiry = (
        datetime.now(timezone.utc)
        + timedelta(minutes=10)
    )

    high_value = data["subtotal"] > MAX_TOTAL

    db.add(
        Confirmation(
            confirmation_id=cid,
            user_id=u.id,
            cart_id=c.id,
            status="pending",
            high_value_approved=False,
            expires_at=expiry.replace(tzinfo=None)
        )
    )

    db.commit()

    if high_value:
        message = (
            "This order exceeds ₹2,000. "
            "Separate explicit approval is required "
            "before final order confirmation."
        )
    else:
        message = (
            "Review this preview. Explicit confirmation "
            "is required to place the order. "
            "Expires in 10 minutes."
        )

    return {
        "confirmation_id": cid,
        "expires_at": expiry.isoformat(),
        "restaurant_name": r.name,
        "items": data["items"],
        "subtotal": data["subtotal"],
        "estimated_eta_minutes": minutes,
        "eta_note": note,
        "requires_high_value_approval": high_value,
        "high_value_approved": False,
        "message": message
    }


def approve_high_value_order(db, u, cid):
    conf = db.query(Confirmation).filter(
        Confirmation.confirmation_id == cid,
        Confirmation.user_id == u.id,
        Confirmation.status == "pending"
    ).first()

    if not conf:
        raise HTTPException(
            400,
            "Invalid, used, or unavailable confirmation ID."
        )

    expiry = conf.expires_at

    if expiry.tzinfo is None:
        expiry = expiry.replace(tzinfo=timezone.utc)

    if expiry <= datetime.now(timezone.utc):
        conf.status = "expired"
        db.commit()

        raise HTTPException(
            400,
            "Confirmation expired. Preview again."
        )

    c = db.query(Cart).filter(
        Cart.id == conf.cart_id,
        Cart.user_id == u.id,
        Cart.status == "active"
    ).first()

    if not c:
        raise HTTPException(
            400,
            "Confirmed cart is no longer active."
        )

    data = cart_data(db, c)

    if not data["items"]:
        raise HTTPException(400, "Cart is empty.")

    if data["subtotal"] <= MAX_TOTAL:
        raise HTTPException(
            400,
            "Additional high-value approval is not required."
        )

    r = db.query(Restaurant).filter(
        Restaurant.id == data["restaurant_id"]
    ).first()

    if not r:
        raise HTTPException(404, "Restaurant not found")

    ensure_delivery_city(u, r)

    if not is_open(r):
        raise HTTPException(
            400,
            "Restaurant is currently closed."
        )

    ds = db.query(Dish).filter(
        Dish.id.in_([
            x["dish_id"] for x in data["items"]
        ])
    ).all()

    if len(safe_dishes(u, ds)) != len(ds):
        raise HTTPException(
            400,
            "Cart violates your current diet/allergen profile."
        )

    conf.high_value_approved = True
    db.commit()

    return {
        "approved": True,
        "subtotal": data["subtotal"],
        "message": (
            "High-value approval recorded. "
            "The order still requires final confirmation."
        )
    }


def order_json(db, u, o):
    r = db.query(Restaurant).filter(
        Restaurant.id == o.restaurant_id
    ).first()

    items = db.query(OrderItem).filter(
        OrderItem.order_id == o.id
    ).all()

    return {
        "id": o.id,
        "restaurant_id": o.restaurant_id,
        "restaurant_name": r.name if r else "Unknown",
        "delivery_address": o.delivery_address,
        "total_amount": float(o.total_amount),
        "status": o.status,
        "created_at": (
            o.created_at.isoformat()
            if o.created_at else None
        ),
        "items": [
            {
                "dish_id": i.dish_id,
                "dish_name": i.dish_name,
                "quantity": i.quantity,
                "unit_price": float(i.unit_price),
                "line_total": round(
                    float(i.unit_price) * i.quantity, 2
                )
            }
            for i in items
        ]
    }


def place_order(db, u, cid):
    # Row lock: two concurrent requests cannot both use one confirmation.
    conf = db.query(Confirmation).filter(
        Confirmation.confirmation_id == cid,
        Confirmation.user_id == u.id,
        Confirmation.status == "pending"
    ).with_for_update().first()

    if not conf:
        raise HTTPException(
            400,
            "Invalid, used, or unavailable confirmation ID."
        )

    expiry = conf.expires_at

    if expiry.tzinfo is None:
        expiry = expiry.replace(tzinfo=timezone.utc)

    if expiry <= datetime.now(timezone.utc):
        conf.status = "expired"
        db.commit()

        raise HTTPException(
            400,
            "Confirmation expired. Preview again."
        )

    c = db.query(Cart).filter(
        Cart.id == conf.cart_id,
        Cart.user_id == u.id,
        Cart.status == "active"
    ).first()

    if not c:
        raise HTTPException(
            400,
            "Confirmed cart is no longer active."
        )

    data = cart_data(db, c)

    if not data["items"]:
        raise HTTPException(400, "Cart is empty.")

    if (
        data["subtotal"] > MAX_TOTAL
        and not conf.high_value_approved
    ):
        raise HTTPException(
            400,
            "This order exceeds ₹2,000. "
            "Explicit high-value approval is required."
        )

    r = db.query(Restaurant).filter(
        Restaurant.id == data["restaurant_id"]
    ).first()

    if not r:
        raise HTTPException(404, "Restaurant not found")

    ensure_delivery_city(u, r)

    if not is_open(r):
        raise HTTPException(
            400,
            "Restaurant is currently closed."
        )

    ds = db.query(Dish).filter(
        Dish.id.in_([
            x["dish_id"] for x in data["items"]
        ])
    ).all()

    if len(safe_dishes(u, ds)) != len(ds):
        raise HTTPException(
            400,
            "Cart violates your current diet/allergen profile."
        )

    address = (u.address or "").strip()

    if not address:
        raise HTTPException(
            400,
            "Add a delivery address to your profile "
            "before placing an order."
        )

    o = Order(
        user_id=u.id,
        restaurant_id=r.id,
        delivery_address=address,
        total_amount=data["subtotal"],
        status="PLACED"
    )

    db.add(o)
    db.flush()

    for x in data["items"]:
        db.add(
            OrderItem(
                order_id=o.id,
                dish_id=x["dish_id"],
                dish_name=x["dish_name"],
                quantity=x["quantity"],
                unit_price=x["unit_price"]
            )
        )

    conf.status = "used"
    conf.used_at = datetime.now(
        timezone.utc
    ).replace(tzinfo=None)

    c.status = "ordered"

    db.commit()
    db.refresh(o)

    return order_json(db, u, o)


def refresh_status(db, o):
    if o.status in {"CANCELLED", "DELIVERED"}:
        return

    if not o.created_at:
        return

    created = o.created_at

    if created.tzinfo is None:
        created = created.replace(tzinfo=timezone.utc)

    elapsed = (
        datetime.now(timezone.utc) - created
    ).total_seconds() / 60

    target = "PLACED"

    for stage, minute in STAGES:
        if elapsed >= minute:
            target = stage

    current = next(
        (i for i, (s, _) in enumerate(STAGES)
         if s == o.status),
        0
    )

    new = next(
        (i for i, (s, _) in enumerate(STAGES)
         if s == target),
        0
    )

    if new > current:
        o.status = target
        db.commit()
        db.refresh(o)


def list_orders(db, u, limit=50):
    orders = db.query(Order).filter(
        Order.user_id == u.id
    ).order_by(Order.id.desc()).limit(limit).all()

    for o in orders:
        refresh_status(db, o)

    return [order_json(db, u, o) for o in orders]


def track_order(db, u, order_id):
    o = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == u.id
    ).first()

    if not o:
        raise HTTPException(404, "Order not found")

    refresh_status(db, o)

    return order_json(db, u, o)


def cancel_order(db, u, order_id):
    o = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == u.id
    ).first()

    if not o:
        raise HTTPException(404, "Order not found")

    refresh_status(db, o)

    if o.status in {
        "OUT_FOR_DELIVERY",
        "DELIVERED",
        "CANCELLED"
    }:
        raise HTTPException(
            400,
            f"Order in {o.status} status cannot be cancelled."
        )

    o.status = "CANCELLED"
    db.commit()

    return order_json(db, u, o)