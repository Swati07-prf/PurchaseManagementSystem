# Implementation Phases

Checklist status is updated after the corresponding work is verified.

## Phase 0: Inspect and migrate

- [x] Inspect existing source, database scripts, frontend, and project documentation.
- [x] Preserve the PostgreSQL Compose service, existing data design, sample records, frontend, and project guidance.
- [x] Translate the schema and sample data into SQLAlchemy models and Alembic revisions.
- [x] Replace the backend foundation with FastAPI, Python settings, logging, and PostgreSQL connectivity.
- [x] Configure the editor, environment template, and Python project tools.

## Phase 1: Database

- [x] Create normalized PostgreSQL tables, checks, foreign keys, and indexes.
- [x] Add schema and sample-data revisions.
- [x] Start the PostgreSQL 16 Compose service and apply migrations.

## Phase 2: CRUD APIs

- [x] Implement category, supplier, product, and purchase-order routes through service and repository layers.
- [x] Add request validation, pagination, filtering, and common error responses.
- [x] Confirm API behavior using the PostgreSQL-backed test suite.

## Phase 3: Stock and transactions

- [x] Centralize stock changes with row-level locking and an append-only transaction ledger.
- [x] Receive purchase orders atomically and reject invalid state transitions.
- [x] Verify insufficient-stock handling and concurrent issues.

## Phase 4: Dashboard APIs

- [x] Add summary, low-stock, recent-transaction, and stock-by-category endpoints.
- [x] Display the alert, metrics, transaction history, and category chart in the dashboard.

## Phase 5: React frontend

- [x] Connect the shared Axios client to the configured API URL and translate request/response field names.
- [x] Provide responsive product, supplier, purchase-order, and stock-movement pages.
- [x] Add search/filter controls, pagination, validation, confirmations, loading and empty states, and error toasts.

## Phase 6: Tests

- [x] Add Python unit and PostgreSQL-backed API/integration/concurrency tests.
- [x] Add frontend tests for product forms and low-stock dashboard alert.
- [x] Run Python lint/format and frontend tests/build.

## Phase 8: Documentation and final verification

- [x] Rewrite setup, architecture, database, API, testing, and phase documentation.
- [x] Remove obsolete backend artifacts and the requested modernization metadata after migration.
- [x] Remove the empty nested project folder; no files needed to be merged.
- [x] Run final database, API, backend test, frontend test, and production build checks.
- [x] Search project-owned files for obsolete runtime and build-tool references.

## Vercel and Neon deployment preparation

- [x] Add a Vercel Python function entry point and serverless route configuration.
- [x] Normalize Neon connection URLs, require TLS for serverless, and disable connection pooling on Vercel.
- [x] Keep ML dependencies out of production requirements and provide SQL retrieval fallback.
- [x] Remove the retired assistant UI and API and migrate away its generated embedding table.
- [x] Configure separate Vercel frontend/backend roots, SPA routing, deployment environment templates, and Neon migration instructions.
