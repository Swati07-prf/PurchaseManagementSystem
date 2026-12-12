# Architecture

## Local development

```text
React + Vite (localhost:5173)
    | REST / JSON (localhost:8000)
    v
FastAPI -> services -> repositories -> SQLAlchemy -> PostgreSQL 16
```

## Vercel deployment

```text
One Vercel project (Services)
    ├── /, /products, ... -> Vite frontend service
    └── /api, /health, /docs -> FastAPI backend service
                                  |
                                  | PostgreSQL + SSL, NullPool
                                  v
                             Neon PostgreSQL
```

The root `vercel.json` declares both services and routes requests by path. Import the repository as one Vercel project with the project root left at the repository root. The frontend calls the backend through same-origin `/api` paths. Run Alembic from a trusted local environment against Neon before deploying. Vercel Services are currently in Beta.

## Backend boundaries

- **Routers** define HTTP paths, query parameters, dependency injection, and response schemas.
- **Services** enforce business rules and own transaction boundaries.
- **Repositories** express database queries and locking behavior.
- **Pydantic schemas** validate request input and define API output.
- **SQLAlchemy models** represent persisted tables; routers return schemas rather than ORM entities.

The database session is injected with FastAPI dependencies. Schema changes are applied only by Alembic; application startup does not create tables.

## Stock integrity

`StockService` is the only service that changes `product.current_stock` or writes a `stock_transaction`. Each stock action locks its product row, validates the resulting quantity, updates stock, and inserts the ledger row within the same database transaction. Purchase-order receiving locks the order and products, records one receipt per line, and updates the order state atomically.

The non-negative stock rule is enforced by service validation and a database check constraint. The ledger records the resulting stock after each movement.

## HTTP behavior

The API uses a single JSON error shape for validation, missing resources, conflicts, invalid state, and unexpected failures. Request IDs are accepted or generated, included in response headers, and attached to application logs. Cross-origin requests are restricted to the configured frontend origin.

