import os
from contextvars import ContextVar
from typing import Optional

from fastapi import HTTPException
from starlette.responses import JSONResponse

from mcp.server.fastmcp import FastMCP

from app.database import SessionLocal
from app.models import User
from app.services.security import decode_access_token

from app.services.commerce import (
    search_restaurants as commerce_search_restaurants,
    get_menu as commerce_get_menu,
    add_to_cart as commerce_add_to_cart,
    view_cart as commerce_view_cart,
    preview_order as commerce_preview_order,
    place_order as commerce_place_order,
    track_order as commerce_track_order,
    cancel_order as commerce_cancel_order,
    update_cart_item as commerce_update_cart_item,
    remove_cart_item as commerce_remove_cart_item,
    clear_cart as commerce_clear_cart,
)


# Stores the authenticated user's ID for the current request.
current_user_id = ContextVar("current_user_id", default=None)


# Create MCP server.
mcp = FastMCP("Twiggy Genie", stateless_http=True)

# Public hostnames allowed to reach /mcp, e.g. "api.example.com".
# Localhost stays allowed; DNS rebinding protection stays on.
mcp.settings.transport_security.allowed_hosts.extend(
    h.strip() for h in os.getenv("MCP_ALLOWED_HOSTS", "").split(",") if h.strip()
)


# Authenticate incoming HTTP requests.
class BearerAuthMiddleware:

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):

        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        headers = dict(scope.get("headers", []))

        authorization = headers.get(b"authorization", b"").decode()

        if not authorization.startswith("Bearer "):
            response = JSONResponse(
                {"detail": "Missing bearer token"},
                status_code=401
            )
            await response(scope, receive, send)
            return

        token = authorization.split(" ", 1)[1].strip()

        try:
            payload = decode_access_token(token)
        except Exception:
            payload = None

        if not payload or not payload.get("sub"):
            response = JSONResponse(
                {"detail": "Invalid or expired token"},
                status_code=401
            )
            await response(scope, receive, send)
            return

        try:
            user_id = int(payload["sub"])
        except (ValueError, TypeError):
            response = JSONResponse(
                {"detail": "Invalid token"},
                status_code=401
            )
            await response(scope, receive, send)
            return

        db = SessionLocal()

        try:
            user = db.query(User).filter(User.id == user_id).first()

            if not user:
                response = JSONResponse(
                    {"detail": "User not found"},
                    status_code=401
                )
                await response(scope, receive, send)
                return

        finally:
            db.close()

        context_token = current_user_id.set(user_id)

        try:
            await self.app(scope, receive, send)
        finally:
            current_user_id.reset(context_token)


# Fetch the authenticated user for each tool execution.
def execute_for_user(operation):

    user_id = current_user_id.get()

    if user_id is None:
        raise ValueError("Authentication required.")

    db = SessionLocal()

    try:
        user = db.query(User).filter(User.id == user_id).first()

        if not user:
            raise ValueError("Authenticated user not found.")

        return operation(db, user)

    except HTTPException as exc:
        raise ValueError(str(exc.detail))

    finally:
        db.close()


# TOOL 1: Search restaurants
@mcp.tool()
def search_restaurants(
    city: Optional[str] = None,
    cuisine: Optional[str] = None,
    min_rating: Optional[float] = None,
    max_price_band: Optional[int] = None,
    open_only: bool = True,
    diet_compatible: bool = True,
    max_eta_minutes: Optional[int] = None
) -> list:

    """Search restaurants using city, cuisine, rating, price, diet and ETA filters."""

    return execute_for_user(
        lambda db, user: commerce_search_restaurants(
            db,
            user,
            city,
            cuisine,
            min_rating,
            max_price_band,
            open_only,
            diet_compatible,
            max_eta_minutes
        )
    )


# TOOL 2: Get restaurant menu
@mcp.tool()
def get_menu(restaurant_id: str) -> dict:

    """Get the menu of a restaurant, filtered by the user's diet and allergens."""

    return execute_for_user(
        lambda db, user: commerce_get_menu(
            db, user, restaurant_id
        )
    )


# TOOL 3: Add dish to cart
@mcp.tool()
def add_to_cart(dish_id: str, quantity: int = 1) -> dict:

    """Add a dish to the authenticated user's cart."""

    if quantity < 1 or quantity > 50:
        raise ValueError("Quantity must be between 1 and 50.")

    return execute_for_user(
        lambda db, user: commerce_add_to_cart(
            db, user, dish_id, quantity
        )
    )


# TOOL 4: View cart
@mcp.tool()
def view_cart() -> dict:

    """View the authenticated user's current shopping cart."""

    return execute_for_user(
        lambda db, user: commerce_view_cart(db, user)
    )


# TOOL 5: Preview order
@mcp.tool()
def preview_order() -> dict:

    """Generate an order preview and confirmation ID. Does not place the order."""

    return execute_for_user(
        lambda db, user: commerce_preview_order(db, user)
    )


# TOOL 6: Place order
@mcp.tool()
def place_order(confirmation_id: str) -> dict:

    """Place an order using a valid, unexpired preview confirmation ID."""

    return execute_for_user(
        lambda db, user: commerce_place_order(
            db, user, confirmation_id
        )
    )


# TOOL 7: Track order
@mcp.tool()
def track_order(order_id: int) -> dict:

    """Track the status of an order belonging to the authenticated user."""

    return execute_for_user(
        lambda db, user: commerce_track_order(
            db, user, order_id
        )
    )


# TOOL 8: Cancel order
@mcp.tool()
def cancel_order(order_id: int) -> dict:

    """Cancel an eligible order belonging to the authenticated user."""

    return execute_for_user(
        lambda db, user: commerce_cancel_order(
            db, user, order_id
        )
    )


@mcp.tool()
def update_cart_item(item_id: int, quantity: int) -> dict:

    """Set the quantity of a cart line. item_id is the cart item 'id' from view_cart, not dish_id."""

    if quantity < 1 or quantity > 50:
        raise ValueError("Quantity must be between 1 and 50.")

    return execute_for_user(
        lambda db, user: commerce_update_cart_item(db, user, item_id, quantity)
    )


@mcp.tool()
def remove_cart_item(item_id: int) -> dict:

    """Remove a cart line. item_id is the cart item 'id' from view_cart, not dish_id."""

    return execute_for_user(
        lambda db, user: commerce_remove_cart_item(db, user, item_id)
    )


@mcp.tool()
def clear_cart() -> dict:

    """Remove every item from the user's cart. Only when explicitly asked."""

    return execute_for_user(
        lambda db, user: commerce_clear_cart(db, user)
    )


# Create the Streamable HTTP application.
mcp_http_app = BearerAuthMiddleware(
    mcp.streamable_http_app()
)