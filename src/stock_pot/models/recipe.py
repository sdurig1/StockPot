from datetime import datetime
from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from stock_pot.constants import (
    PANTRY_NAME_MAX_LEN,
    PANTRY_UNIT_MAX_LEN,
    RECIPE_NAME_MAX_LEN,
    RECIPE_URL_MAX_LEN,
)
from stock_pot.database import Base


class Recipe(Base):
    __tablename__ = "recipes"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(
        String(RECIPE_NAME_MAX_LEN), unique=True, index=True
    )
    instructions: Mapped[str | None] = mapped_column(Text, default=None)
    servings: Mapped[int] = mapped_column(Integer, default=1)
    source_url: Mapped[str | None] = mapped_column(
        String(RECIPE_URL_MAX_LEN), default=None
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), onupdate=func.now()
    )

    # One-to-Many relationship: deleting a Recipe deletes its RecipeIngredients
    ingredients: Mapped[list["RecipeIngredient"]] = relationship(
        back_populates="recipe",
        cascade="all, delete-orphan",
    )


class RecipeIngredient(Base):
    __tablename__ = "recipe_ingredients"

    id: Mapped[int] = mapped_column(primary_key=True)
    recipe_id: Mapped[int] = mapped_column(
        ForeignKey("recipes.id", ondelete="CASCADE"), index=True
    )
    name: Mapped[str] = mapped_column(String(PANTRY_NAME_MAX_LEN), index=True)
    quantity: Mapped[float] = mapped_column(Float, default=0.0)
    unit: Mapped[str] = mapped_column(
        String(PANTRY_UNIT_MAX_LEN), default="count")

    recipe: Mapped["Recipe"] = relationship(back_populates="ingredients")
