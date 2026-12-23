from sqlalchemy import Boolean, CheckConstraint, Float, ForeignKey, Integer, JSON, String, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base

class Dish(Base):
    __tablename__ = "dishes"
    __table_args__ = (
        CheckConstraint("veg_type IN ('veg', 'egg', 'nonveg')", name="ck_dish_veg_type"),
        CheckConstraint("spice_level >= 0 AND spice_level <= 5", name="ck_dish_spice_level"),
        CheckConstraint("price >= 0", name="ck_dish_price_nonnegative"),
        CheckConstraint("prep_minutes > 0", name="ck_dish_prep_positive"),
        CheckConstraint("rating >= 0 AND rating <= 5", name="ck_dish_rating"),
        Index("ix_dishes_restaurant_price", "restaurant_id", "price"),
    )

    id: Mapped[str] = mapped_column(String(8), primary_key=True)
    restaurant_id: Mapped[str] = mapped_column(ForeignKey("restaurants.id", ondelete="CASCADE"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    veg_type: Mapped[str] = mapped_column(String(10), nullable=False, index=True)
    jain_friendly: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, index=True)
    spice_level: Mapped[int] = mapped_column(Integer, nullable=False, default=0, index=True)
    allergens: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    price: Mapped[int] = mapped_column(Integer, nullable=False)
    prep_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    rating: Mapped[float] = mapped_column(Float, nullable=False)

    restaurant: Mapped["Restaurant"] = relationship(back_populates="dishes")
