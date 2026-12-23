from pydantic import BaseModel, Field

class CartItemAddRequest(BaseModel):
    dish_id: str
    quantity: int = Field(default=1, ge=1, le=50)

class CartItemUpdateRequest(BaseModel):
    quantity: int = Field(ge=1, le=50)

class PlaceOrderRequest(BaseModel):
    confirmation_id: str = Field(min_length=20, max_length=100)
