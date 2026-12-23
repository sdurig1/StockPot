# Models (`models/`)

Defines the **SQLAlchemy ORM table models** that map Python classes to PostgreSQL tables.

## Responsibilities
* Define database tables, columns, data types, defaults, and constraints (`UNIQUE`, `NOT NULL`, `ForeignKey`).
* Establish relationships between tables (e.g., `Recipe` to `RecipeIngredient` with cascade deletes).
* Serve as the source of truth for **Alembic** when auto-generating database migrations.

## Guidelines
* Keep API request/response validation out of this folder (see `schemas/`).
* Any new model file created here must be imported in `models/__init__.py` so Alembic detects it during `alembic revision --autogenerate`.
