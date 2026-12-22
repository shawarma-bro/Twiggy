from sqlalchemy import Column, Integer, String, ForeignKey, Float

from app.database import Base


class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, index=True)

    order_id = Column(
        Integer,
        ForeignKey("orders.id"),
        nullable=False
    )

    dish_id = Column(
        String(20),
        ForeignKey("dishes.id"),
        nullable=False
    )

    dish_name = Column(String(150), nullable=False)

    quantity = Column(Integer, nullable=False)

    unit_price = Column(Float, nullable=False)