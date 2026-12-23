# Tests (`tests/`)

Contains the automated **`pytest`** integration test suite for the StockPot API.

## Structure
* `conftest.py`: Configures an isolated in-memory SQLite database and overrides FastAPI's `get_db` dependency so every test runs on a fresh, temporary database without touching PostgreSQL.
* `test_*.py`: End-to-end HTTP tests using FastAPI's `TestClient` to verify status codes, data normalization, validation errors, and database persistence.

## Running Tests
```powershell
docker compose exec api pytest -v
