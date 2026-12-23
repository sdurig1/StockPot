from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.orm import Session

from stock_pot.config import settings
from stock_pot.database import get_db
from stock_pot.routers import pantry, recipe

app = FastAPI(title=settings.app_name)

app.include_router(pantry.router, prefix="/pantry", tags=["Pantry"])
app.include_router(recipe.router, prefix="/recipes", tags=["Recipes"])


@app.get("/health")
def health_check(db: Session = Depends(get_db)) -> dict[str, str]:
    """Verify the API is running and can query PostgreSQL."""
    db.execute(text("SELECT 1"))
    return {"status": "healthy", "database": "connected"}
