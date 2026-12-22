from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.sql import func

from app.database import Base


class Confirmation(Base):
    __tablename__ = "confirmations"

    id = Column(Integer, primary_key=True, index=True)

    confirmation_id = Column(
        String(100),
        unique=True,
        nullable=False,
        index=True
    )

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    cart_id = Column(Integer, ForeignKey("carts.id"), nullable=False)

    status = Column(String(20), default="pending")

    expires_at = Column(DateTime, nullable=False)

    used_at = Column(DateTime, nullable=True)

    created_at = Column(DateTime, server_default=func.now())