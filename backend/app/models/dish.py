from sqlalchemy import Column, String, Integer, Float, Boolean, JSON, ForeignKey

from app.database import Base


class Dish(Base):
    __tablename__ = "dishes"

    id = Column(String(20), primary_key=True)

    restaurant_id = Column(
        String(20),
        ForeignKey("restaurants.id"),
        nullable=False,
        index=True
    )

    name = Column(String(150), nullable=False)

    veg_type = Column(String(20), nullable=False)

    jain_friendly = Column(Boolean, default=False)

    spice_level = Column(Integer)

    allergens = Column(JSON, nullable=True)

    price = Column(Float, nullable=False)

    prep_minutes = Column(Integer)

    rating = Column(Float)