# Schemas (`schemas/`)

Defines the **Pydantic v2 data contracts** that control what data enters and leaves the FastAPI endpoints.

## Responsibilities
* Validate incoming JSON payloads (enforcing string lengths, positive numbers, and non-null fields).
* Normalize and clean input data (e.g., stripping extra whitespace and converting item/recipe names to Title Case).
* Serialize SQLAlchemy ORM objects (`from_attributes=True`) into clean JSON responses while hiding internal database details.

## Naming Convention
### Database-Backed CRUD Resources
* `*Base`: Shared fields and validation rules.
* `*Create`: Payload required for `POST` requests.
* `*Update`: All-optional fields (`| None`) for partial `PATCH` updates.
* `*Response`: Output shape returned by the API, including database-generated `id` and timestamps.

### Action & Calculation Endpoints (Non-Table)
* `*Request`: Input parameters passed to an action or calculation endpoint (e.g., `ShoppingListRequest`).
* `*Item` / `*Response`: Structured output objects returned by the calculation (e.g., `ShoppingListItem`, `ShoppingListResponse`).