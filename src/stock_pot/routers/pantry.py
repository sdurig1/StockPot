from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from stock_pot.database import get_db
from stock_pot.models.pantry import PantryItem
from stock_pot.schemas.pantry import (
    PantryItemCreate,
    PantryItemResponse,
    PantryItemUpdate,
    normalize_title_text,
)

router = APIRouter()


@router.post("/", response_model=PantryItemResponse, status_code=status.HTTP_201_CREATED)
def create_pantry_item(
    item: PantryItemCreate, db: Session = Depends(get_db)
) -> PantryItem:
    """Add a new item to a pantry/fridge location."""
    db_item = PantryItem(**item.model_dump())
    db.add(db_item)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"'{item.name}' already exists. Use PATCH to update quantity.",
        )
    db.refresh(db_item)
    return db_item


@router.get("/", response_model=list[PantryItemResponse])
def list_pantry_items(
    location: str | None = None, db: Session = Depends(get_db)
) -> list[PantryItem]:
    """List all pantry items, optionally filtered by location."""
    stmt = select(PantryItem).order_by(PantryItem.name)
    if location:
        stmt = stmt.where(PantryItem.location ==
                          normalize_title_text(location))
    return list(db.scalars(stmt).all())


@router.get("/{item_id}", response_model=PantryItemResponse)
def get_pantry_item(item_id: int, db: Session = Depends(get_db)) -> PantryItem:
    """Retrieve a single pantry item by its ID."""
    db_item = db.get(PantryItem, item_id)
    if not db_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
    return db_item


@router.patch("/{item_id}", response_model=PantryItemResponse)
def update_pantry_item(
    item_id: int, updates: PantryItemUpdate, db: Session = Depends(get_db)
) -> PantryItem:
    """Partially update an item (e.g., increase/decrease quantity or move location)."""
    db_item = db.get(PantryItem, item_id)
    if not db_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")

    # exclude_unset=True ignores fields the user didn't include in the JSON request
    for field, value in updates.model_dump(exclude_unset=True).items():
        setattr(db_item, field, value)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Another entry with that name and location already exists.",
        )
    db.refresh(db_item)
    return db_item


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_pantry_item(item_id: int, db: Session = Depends(get_db)) -> None:
    """Remove an item from the pantry completely."""
    db_item = db.get(PantryItem, item_id)
    if not db_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")

    db.delete(db_item)
    db.commit()
