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
Vercel static frontend (Vite)
          |
          | HTTPS / JSON, VITE_API_URL
          v
Vercel Python serverless function (FastAPI)
          |
          | PostgreSQL + SSL, NullPool
          v
Neon PostgreSQL (pooled connection string)
```

The frontend and backend are separate Vercel projects rooted at `frontend` and `backend` in the same repository. Vercel auto-detects the supported Python runtime from the FastAPI entrypoint; the backend config sets its function duration and rewrite. Run Alembic from a trusted local environment against Neon before deploying the API.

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

