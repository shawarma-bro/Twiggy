from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime
from sqlalchemy.sql import func

from app.database import Base


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    restaurant_id = Column(
        String(20),
        ForeignKey("restaurants.id"),
        nullable=False
    )

    delivery_address = Column(String(255), nullable=False)

    total_amount = Column(Float, nullable=False)

    status = Column(String(30), default="PLACED")

    created_at = Column(DateTime, server_default=func.now())

    updated_at = Column(
        DateTime,
        server_default=func.now(),
        onupdate=func.now()
    )