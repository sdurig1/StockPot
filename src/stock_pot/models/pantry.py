from datetime import datetime
from sqlalchemy import DateTime, Float, UniqueConstraint, String, func
from sqlalchemy.orm import Mapped, mapped_column

from stock_pot.database import Base


class PantryItem(Base):
    __tablename__ = "pantry_items"
    # Allow items to be in multiple locations such as pantry and fridge, so keep separate counts
    __table_args__ = (
        UniqueConstraint("name", "location",
                         name="uq_pantry_item_name_location"),
    )

    # Primary Key: Unique ID for every row (1, 2, 3...)
    id: Mapped[int] = mapped_column(primary_key=True)

    # Name should be unique and indexed for faster lookups
    name: Mapped[str] = mapped_column(String(100), index=True)

    # Where it's stored (e.g., "Pantry", "Fridge", "Freezer", "Spice Rack")
    location: Mapped[str] = mapped_column(String(50), default="Pantry")

    # Quantity set to float in case you have half a gallon left or something
    quantity: Mapped[float] = mapped_column(Float, default=0.0)

    # What unit of measurement (e.g., "oz", "lb", "g", "ml", "cup", "tsp")
    unit: Mapped[str] = mapped_column(String(30), default="count")

    notes: Mapped[str | None] = mapped_column(String(255), default=None)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), onupdate=func.now()
    )
