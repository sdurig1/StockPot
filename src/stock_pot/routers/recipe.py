from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from stock_pot.database import get_db
from stock_pot.models.recipe import Recipe, RecipeIngredient
from stock_pot.schemas.recipe import (
    RecipeCreate,
    RecipeIngredientCreate,
    RecipeIngredientResponse,
    RecipeResponse,
    RecipeUpdate,
)

router = APIRouter()


# Post Request, create a row in Recipe Table
@router.post("/", response_model=RecipeResponse, status_code=status.HTTP_201_CREATED)
def create_recipe(recipe_in: RecipeCreate, db: Session = Depends(get_db)) -> Recipe:
    """Create a new recipe along with its initial list of ingredients."""
    db_recipe = Recipe(
        name=recipe_in.name,
        instructions=recipe_in.instructions,
        servings=recipe_in.servings,
        source_url=recipe_in.source_url,
        # Convert Pydantic ingredients to SQLAlchemy RecipeIngredient row objects
        ingredients=[
            RecipeIngredient(**ing.model_dump()) for ing in recipe_in.ingredients
        ],
    )
    db.add(db_recipe)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Recipe '{recipe_in.name}' already exists.",
        )
    db.refresh(db_recipe)
    return db_recipe


# Get Request, get all recipes from Recipe Table
@router.get("/", response_model=list[RecipeResponse])
def list_recipes(db: Session = Depends(get_db)) -> list[Recipe]:
    """List all recipes with their ingredients."""
    stmt = (
        select(Recipe)
        .options(selectinload(Recipe.ingredients))
        .order_by(Recipe.name)
    )
    return list(db.scalars(stmt).all())


# Get Request, get a single recipe by ID from Recipe Table
@router.get("/{recipe_id}", response_model=RecipeResponse)
def get_recipe(recipe_id: int, db: Session = Depends(get_db)) -> Recipe:
    """Retrieve a single recipe and its ingredients by ID."""
    stmt = (
        select(Recipe)
        .options(selectinload(Recipe.ingredients))
        .where(Recipe.id == recipe_id)
    )
    db_recipe = db.scalar(stmt)
    if not db_recipe:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Recipe not found"
        )
    return db_recipe


# Patch/Update Request, update a recipe by ID in Recipe Table
@router.patch("/{recipe_id}", response_model=RecipeResponse)
def update_recipe(
    recipe_id: int, updates: RecipeUpdate, db: Session = Depends(get_db)
) -> Recipe:
    """Partially update recipe details and/or replace its full ingredient list."""
    db_recipe = db.get(Recipe, recipe_id)
    if not db_recipe:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Recipe not found"
        )

    update_data = updates.model_dump(exclude_unset=True)

    # If a new ingredients list was provided, replace the old list (delete-orphan cleans up)
    if "ingredients" in update_data:
        new_ingredients = update_data.pop("ingredients")
        db_recipe.ingredients = [
            RecipeIngredient(**ing) for ing in new_ingredients
        ]

    for field, value in update_data.items():
        setattr(db_recipe, field, value)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Another recipe with that name already exists.",
        )
    db.refresh(db_recipe)
    return db_recipe


# Delete Request, delete a recipe by ID from Recipe Table
@router.delete("/{recipe_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_recipe(recipe_id: int, db: Session = Depends(get_db)) -> None:
    """Delete a recipe and cascade-delete all of its ingredients."""
    db_recipe = db.get(Recipe, recipe_id)
    if not db_recipe:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Recipe not found"
        )

    db.delete(db_recipe)
    db.commit()


# --- Single-Ingredient Sub-Routes ---


# Add a single ingredient to an existing recipe
@router.post(
    "/{recipe_id}/ingredients",
    response_model=RecipeIngredientResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_recipe_ingredient(
    recipe_id: int,
    ingredient: RecipeIngredientCreate,
    db: Session = Depends(get_db),
) -> RecipeIngredient:
    """Append a single ingredient to an existing recipe."""
    db_recipe = db.get(Recipe, recipe_id)
    if not db_recipe:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Recipe not found"
        )
    db_ingredient = RecipeIngredient(
        recipe_id=recipe_id, **ingredient.model_dump())
    db.add(db_ingredient)
    db.commit()
    db.refresh(db_ingredient)
    return db_ingredient


# Remove a single ingredient from an existing recipe
@router.delete(
    "/{recipe_id}/ingredients/{ingredient_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_recipe_ingredient(
    recipe_id: int, ingredient_id: int, db: Session = Depends(get_db)
) -> None:
    """Remove a single ingredient from a recipe."""
    stmt = select(RecipeIngredient).where(
        RecipeIngredient.id == ingredient_id,
        RecipeIngredient.recipe_id == recipe_id,
    )
    db_ingredient = db.scalar(stmt)
    if not db_ingredient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ingredient not found on this recipe",
        )

    db.delete(db_ingredient)
    db.commit()
