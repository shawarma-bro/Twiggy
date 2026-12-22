from sqlalchemy import Column, Integer, String, ForeignKey, Float
from app.database import Base


class CartItem(Base):
    __tablename__ = "cart_items"

    id = Column(Integer, primary_key=True, index=True)

    cart_id = Column(Integer, ForeignKey("carts.id"), nullable=False)

    dish_id = Column(
        String(20),
        ForeignKey("dishes.id"),
        nullable=False
    )

    quantity = Column(Integer, default=1)

    unit_price = Column(Float, nullable=False)