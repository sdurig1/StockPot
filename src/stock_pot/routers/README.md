# Routers (`routers/`)

Defines the **FastAPI HTTP endpoints** (`APIRouter`) grouped by domain resource.

## Responsibilities
* Handle incoming HTTP requests (`GET`, `POST`, `PATCH`, `DELETE`), query parameters, and path parameters.
* Manage database sessions via FastAPI's `Depends(get_db)` dependency injection.
* Execute SQLAlchemy queries, commit or roll back transactions, and translate database errors (such as `IntegrityError` or missing rows) into standard HTTP status codes (`404`, `409`, `422`).

## Guidelines
* Every router module here is mounted with a URL prefix and Swagger tag in `src/stock_pot/main.py`.
