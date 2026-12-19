from collections.abc import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from stock_pot.config import settings

# 1. Create resuable connection pool to DB URL from config.py/.env file
# You can set echo=True to see the SQL statements being executed in the console
engine = create_engine(settings.database_url, echo=False)

# 2. Create a factory that creates individual database sessions
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 3. Base class that your table models (in models/) will inherit from


class Base(DeclarativeBase):
    pass

# 4. Dependency function used by FastAPI routes


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        # Yields a database session to the route handler in main.py
        yield db
    finally:
        # Ensures the connection always closes, even if an error occurs
        db.close()
