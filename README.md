# Inventory and Purchase Management System

A small-business inventory application with product and supplier management, purchase orders, stock movements, and low-stock alerts.

## Technology

| Layer | Technology |
|---|---|
| Backend | Python 3.11+, FastAPI, Uvicorn, SQLAlchemy 2, Pydantic 2 |
| Database | PostgreSQL 16 |
| Migrations | Alembic |
| Frontend | React 18, Vite, Tailwind CSS, Axios, Recharts |
| Tests | pytest, FastAPI TestClient, Vitest, React Testing Library |

## Run locally

Requirements: Python 3.11+, Node.js, npm, and Docker Desktop.

1. Copy the environment template and start PostgreSQL:

   ```powershell
   Copy-Item .env.example .env
   docker compose up -d
   ```

   The database is published on port 5432 by default. If another local service already uses that port, set `POSTGRES_PORT=5433` in `.env` and update both database URLs there to use port 5433.

2. Set up and start the API:

   ```powershell
   Set-Location backend
   py -3.11 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install -r requirements-dev.txt
   alembic upgrade head
   uvicorn app.main:app --reload --port 8000
   ```

3. In a second terminal, start the React app:

   ```powershell
   Set-Location frontend
   npm install
   npm run dev
   ```

Open the UI at <http://localhost:5173>, the API at <http://localhost:8000>, and interactive API documentation at <http://localhost:8000/docs>. `GET /health` checks the API-to-database connection.

## Environment

The root `.env` is read by the backend and Docker Compose. Vite reads the same file through its configured environment directory. Set `VITE_API_URL` if the API is hosted somewhere other than `http://localhost:8000`.

Never commit `.env` or real credentials.

## Data and behavior

- Alembic revisions create the schema and sample records. Revision 3 removes the retired assistant's generated embedding table.
- Products, suppliers, categories, purchase orders, and stock transactions are stored in PostgreSQL.
- Receipts, issues, adjustments, and purchase-order receiving update stock and append ledger entries in one transaction. Issues cannot make stock negative.
- Product and supplier deletion is soft deletion, preserving historical records.
- Product search supports case-insensitive name/SKU queries, category and supplier filters, low-stock filtering, sorting, and pagination.
- The frontend translates camelCase form values to the API's snake_case contract.

## Tests

Backend tests require a real PostgreSQL server. They use the dedicated `inventory_test` database, create it if needed, and rebuild its schema before each test; they never use an in-memory database.

```powershell
Set-Location backend
.\.venv\Scripts\Activate.ps1
$env:TEST_DATABASE_URL = "postgresql+psycopg://inventory:inventory@localhost:5432/inventory_test"
pytest
ruff check app alembic tests
ruff format --check app alembic tests
```

Frontend checks:

```powershell
Set-Location frontend
npm test
npm run build
```

## Documentation

- [Implementation phases](docs/PHASES.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Database](docs/DATABASE.md)
- [API](docs/API.md)
- [Testing](docs/TESTING.md)

## Deployment on Vercel

Deploy the frontend and backend together as **one Vercel project** using Vercel Services (Beta). The root [`vercel.json`](vercel.json) declares a Vite frontend service and a FastAPI backend service. It routes `/api`, `/health`, `/docs`, and `/openapi.json` to FastAPI; all other paths go to the frontend. Neon PostgreSQL hosts the database.

1. **Create and initialize Neon.** Create a Neon project and copy its pooled PostgreSQL connection string. From the repository root, activate the backend virtual environment, set the connection string in the current terminal, and run Alembic:

   ```powershell
   Set-Location backend
   .\.venv\Scripts\Activate.ps1
   $env:DATABASE_URL = "postgresql://USER:PASSWORD@YOUR-POOLER-HOST.neon.tech/DATABASE?sslmode=require"
   alembic upgrade head
   ```

   This creates the schema and loads the sample data. Keep the Neon URL private; do not save it in source control. See [the Neon migration guide](backend/scripts/migrate_neon.md).

2. **Import the repository once.** Create one Vercel project connected to this repository. Leave the project root directory at the repository root; do not set it to `frontend` or `backend`. The root `vercel.json` configures both services. Set these project environment variables:
   - `DATABASE_URL`: the Neon pooled connection string
   - `CORS_ORIGINS`: include the deployed project origin, such as `https://your-inventory.vercel.app`
   - Leave `VITE_API_URL` unset in Vercel so the frontend uses same-origin `/api` requests. Its localhost fallback is for local Vite development.

3. **Deploy and verify.** Deploy the project and check `https://your-inventory.vercel.app/`, `/health`, and `/docs`. Both services share the same project domain; no second Vercel project or separate API URL is needed.

The backend expects migrations to be run manually from a trusted local environment; it does not migrate Neon during serverless startup.
