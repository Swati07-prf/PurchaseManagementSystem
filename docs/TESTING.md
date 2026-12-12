# Testing

## Backend

Use Python 3.11+ and a running PostgreSQL 16 server. Backend tests require a dedicated database URL ending in `inventory_test`; they do not use SQLite.

```powershell
Set-Location backend
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
$env:TEST_DATABASE_URL = "postgresql+psycopg://inventory:inventory@localhost:5432/inventory_test"
pytest
pytest --cov=app --cov-report=term-missing
ruff check app alembic tests
ruff format --check app alembic tests
```

The test setup creates `inventory_test` if it does not exist, then rebuilds that database's application schema and applies Alembic before each case. Keep application data out of this dedicated test database.

Coverage includes stock service ledger behavior, request validation and error responses, product search, purchase-order receipt and ledger updates, removed assistant endpoint behavior, and concurrent stock issues. The concurrency test issues twenty one-unit requests against ten units and verifies that exactly ten succeed.

## Frontend

```powershell
Set-Location frontend
npm test
npm run build
```

The UI tests cover product form rendering and the dashboard low-stock alert.

## Vercel function entry point

From `backend`, `uvicorn api.index:app` serves the same FastAPI application exported for Vercel. Verify `/health` and `/api/products` against a migrated PostgreSQL database to check the function import path independently of the Vercel runtime.

## Live smoke check

After applying migrations and starting Uvicorn, request `GET http://localhost:8000/health`. A successful response is `{"status":"ok"}`. Use `http://localhost:5173` to verify the frontend and `http://localhost:8000/docs` to inspect the API.
