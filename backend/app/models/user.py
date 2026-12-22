from sqlalchemy import Column, Integer, String, Float, JSON, DateTime
from sqlalchemy.sql import func

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(100), nullable=False)

    email = Column(String(150), unique=True, nullable=False, index=True)

    password_hash = Column(String(255), nullable=False)

    city = Column(String(100), nullable=False)

    address = Column(String(255), nullable=True)

    diet = Column(String(20), nullable=False)

    allergens = Column(JSON, nullable=True)

    default_budget = Column(Float, default=500)

    created_at = Column(DateTime, server_default=func.now())