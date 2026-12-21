from datetime import datetime
from sqlalchemy import DateTime, Float, String, func
from sqlalchemy.orm import Mapped, mapped_column

from stock_pot.database import Base

from stock_pot.constants import (
    PANTRY_LOCATION_MAX_LEN,
    PANTRY_NAME_MAX_LEN,
    PANTRY_NOTES_MAX_LEN,
    PANTRY_UNIT_MAX_LEN,
)


class PantryItem(Base):
    __tablename__ = "pantry_items"

    # Primary Key: Unique ID for every row (1, 2, 3...)
    id: Mapped[int] = mapped_column(primary_key=True)

    # Name should be unique and indexed for faster lookups
    name: Mapped[str] = mapped_column(
        String(PANTRY_NAME_MAX_LEN), unique=True, index=True)

    # Where it's stored (e.g., "Pantry", "Fridge", "Freezer", "Spice Rack")
    location: Mapped[str] = mapped_column(
        String(PANTRY_LOCATION_MAX_LEN), default="Pantry")

    # Quantity set to float in case you have half a gallon left or something
    quantity: Mapped[float] = mapped_column(Float, default=0.0)

    # What unit of measurement (e.g., "oz", "lb", "g", "ml", "cup", "tsp")
    unit: Mapped[str] = mapped_column(
        String(PANTRY_UNIT_MAX_LEN), default="count")

    notes: Mapped[str | None] = mapped_column(
        String(PANTRY_NOTES_MAX_LEN), default=None)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), onupdate=func.now()
    )
