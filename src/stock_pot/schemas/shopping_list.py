from pydantic import BaseModel, Field


class ShoppingListRequest(BaseModel):
    recipe_ids: list[int] = Field(
        ...,
        min_length=1,
        examples=[[1, 2, 1]],
        description="Planned recipe IDs for the week; duplicates count multiple times.",
    )


class ShoppingListItem(BaseModel):
    name: str
    unit: str
    required_quantity: float
    on_hand_quantity: float | None = None
    on_hand_unit: str | None = None
    needed_quantity: float | None = None
    status: str  # "missing", "insufficient", or "unit_mismatch"


class ShoppingListResponse(BaseModel):
    recipe_ids: list[int]
    items: list[ShoppingListItem]
