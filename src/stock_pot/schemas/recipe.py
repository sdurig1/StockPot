from datetime import datetime
from typing import Any
from pydantic import BaseModel, ConfigDict, Field, field_validator

from stock_pot.constants import (
    PANTRY_NAME_MAX_LEN,
    PANTRY_UNIT_MAX_LEN,
    RECIPE_NAME_MAX_LEN,
    RECIPE_URL_MAX_LEN,
)
from stock_pot.schemas.pantry import normalize_title_text


# --- Ingredient Schemas (Nested inside Recipe) ---

class RecipeIngredientBase(BaseModel):
    name: str = Field(
        ..., min_length=1, max_length=PANTRY_NAME_MAX_LEN, examples=["Olive Oil"]
    )
    quantity: float = Field(..., gt=0.0, examples=[2.0])
    unit: str = Field(
        default="count",
        min_length=1,
        max_length=PANTRY_UNIT_MAX_LEN,
        examples=["tbsp", "lb", "count"],
    )

    @field_validator("name")
    @classmethod
    def clean_ingredient_name(cls, value: str) -> str:
        cleaned = normalize_title_text(value)
        if not cleaned:
            raise ValueError(
                "Ingredient name cannot be blank or whitespace only")
        return cleaned


class RecipeIngredientCreate(RecipeIngredientBase):
    pass


class RecipeIngredientResponse(RecipeIngredientBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


# --- Recipe Schemas ---

class RecipeBase(BaseModel):
    name: str = Field(
        ..., min_length=1, max_length=RECIPE_NAME_MAX_LEN, examples=["Pasta Marinara"]
    )
    instructions: str | None = Field(
        default=None, examples=["Boil pasta, simmer sauce, and toss together."]
    )
    servings: int = Field(default=4, ge=1, examples=[4])
    source_url: str | None = Field(
        default=None,
        max_length=RECIPE_URL_MAX_LEN,
        examples=["https://example.com"],
    )

    @field_validator("name")
    @classmethod
    def clean_recipe_name(cls, value: str) -> str:
        cleaned = normalize_title_text(value)
        if not cleaned:
            raise ValueError("Recipe name cannot be blank or whitespace only")
        return cleaned


class RecipeCreate(RecipeBase):
    ingredients: list[RecipeIngredientCreate] = Field(default_factory=list)

# Uses BaseModel, instead of RecipeBase, because each field should be optional on Update
    name: str | None = Field(default=None, min_length=1,
                             max_length=RECIPE_NAME_MAX_LEN)
    instructions: str | None = None
    servings: int | None = Field(default=None, ge=1)
    source_url: str | None = Field(default=None, max_length=RECIPE_URL_MAX_LEN)
    # If provided, replaces the recipe's ingredient list
    ingredients: list[RecipeIngredientCreate] | None = None

    @field_validator("name", "servings", "ingredients", mode="before")
    @classmethod
    def reject_null(cls, value: Any) -> Any:
        if value is None:
            raise ValueError("Field cannot be null")
        return value

    @field_validator("name")
    @classmethod
    def clean_recipe_name(cls, value: str | None) -> str | None:
        cleaned = normalize_title_text(value)
        if cleaned == "":
            raise ValueError("Recipe name cannot be blank or whitespace only")
        return cleaned


class RecipeUpdate(BaseModel):
    """Allows partial updates to recipe details and/or full ingredient replacement."""

    name: str | None = Field(default=None, min_length=1,
                             max_length=RECIPE_NAME_MAX_LEN)
    instructions: str | None = None
    servings: int | None = Field(default=None, ge=1)
    source_url: str | None = Field(default=None, max_length=RECIPE_URL_MAX_LEN)
    ingredients: list[RecipeIngredientCreate] | None = None

    @field_validator("name", "servings", "ingredients", mode="before")
    @classmethod
    def reject_null(cls, value: Any) -> Any:
        if value is None:
            raise ValueError("Field cannot be null")
        return value

    @field_validator("name")
    @classmethod
    def clean_recipe_name(cls, value: str | None) -> str | None:
        cleaned = normalize_title_text(value)
        if cleaned == "":
            raise ValueError("Recipe name cannot be blank or whitespace only")
        return cleaned


class RecipeResponse(RecipeBase):
    id: int
    created_at: datetime
    updated_at: datetime | None = None
    ingredients: list[RecipeIngredientResponse] = []

    model_config = ConfigDict(from_attributes=True)
