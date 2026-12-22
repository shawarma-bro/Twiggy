from sqlalchemy import Column, String, Float, Boolean, Integer

from app.database import Base


class Restaurant(Base):
    __tablename__ = "restaurants"

    id = Column(String(20), primary_key=True)

    name = Column(String(150), nullable=False)

    city = Column(String(100), nullable=False, index=True)

    cuisine = Column(String(100), nullable=False)

    description = Column(String(500))

    lat = Column(Float)

    lng = Column(Float)

    rating = Column(Float)

    open_hours = Column(String(50))

    is_open = Column(Boolean, default=True)

    price_band = Column(Integer)