from datetime import datetime
from typing import Any
from pydantic import BaseModel, ConfigDict, Field, field_validator

from stock_pot.constants import (
    PANTRY_LOCATION_MAX_LEN,
    PANTRY_NAME_MAX_LEN,
    PANTRY_NOTES_MAX_LEN,
    PANTRY_UNIT_MAX_LEN,
)


def normalize_title_text(value: str | None) -> str | None:
    if value is None:
        return None
    # Strips extra whitespace and converts "olive oil" -> "Olive Oil"
    return " ".join(value.strip().split()).title()


class PantryItemBase(BaseModel):
    """Shared properties across PantryItem schemas."""

    name: str = Field(..., min_length=1,
                      max_length=PANTRY_NAME_MAX_LEN, examples=["Olive Oil"])
    location: str = Field(
        default="Pantry", min_length=1, max_length=PANTRY_LOCATION_MAX_LEN, examples=["Pantry", "Fridge"]
    )
    quantity: float = Field(default=0.0, ge=0.0, examples=[1.5])
    unit: str = Field(
        default="count", min_length=1, max_length=PANTRY_UNIT_MAX_LEN, examples=["oz", "lb", "count"]
    )
    notes: str | None = Field(
        default=None, max_length=PANTRY_NOTES_MAX_LEN, examples=["Extra virgin, cold pressed"]
    )

    @field_validator("name", "location")
    @classmethod
    def clean_title_fields(cls, value: str) -> str:
        cleaned = normalize_title_text(value)
        if not cleaned:
            raise ValueError("Field cannot be blank or whitespace only")
        return cleaned


class PantryItemCreate(PantryItemBase):
    """Validates incoming data when adding a new pantry item."""

    pass


class PantryItemUpdate(BaseModel):
    """Allows partial updates when adjusting counts, units, or locations."""

    name: str | None = Field(default=None, min_length=1,
                             max_length=PANTRY_NAME_MAX_LEN)
    location: str | None = Field(
        default=None, min_length=1, max_length=PANTRY_LOCATION_MAX_LEN)
    quantity: float | None = Field(default=None, ge=0.0)
    unit: str | None = Field(default=None, min_length=1,
                             max_length=PANTRY_UNIT_MAX_LEN)
    notes: str | None = Field(default=None, max_length=PANTRY_NOTES_MAX_LEN)

    @field_validator("name", "location", "quantity", "unit", mode="before")
    @classmethod
    def reject_null(cls, value: Any) -> Any:
        if value is None:
            raise ValueError("Field cannot be null")
        return value

    @field_validator("name", "location")
    @classmethod
    def clean_title_fields(cls, value: str | None) -> str | None:
        cleaned = normalize_title_text(value)
        if cleaned == "":
            raise ValueError("Field cannot be blank or whitespace only")
        return cleaned


class PantryItemResponse(PantryItemBase):
    """Formats the database row returned to the user."""

    id: int
    created_at: datetime
    updated_at: datetime | None = None

    # Lets Pydantic read data directly from SQLAlchemy ORM models
    model_config = ConfigDict(from_attributes=True)
