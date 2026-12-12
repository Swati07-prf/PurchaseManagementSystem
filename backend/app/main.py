import logging
import time
import uuid

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.core.config import allowed_origins
from app.core.database import SessionLocal
from app.core.exceptions import register_exception_handlers
from app.core.logging import configure_logging, request_id_var
from app.routers import (
    categories,
    dashboard,
    products,
    purchase_orders,
    stock,
    suppliers,
    transactions,
)

configure_logging()
logger = logging.getLogger(__name__)

app = FastAPI(title="Inventory & Purchase Management API", version="1.0.0")
register_exception_handlers(app)
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

for router in (
    categories.router,
    suppliers.router,
    products.router,
    stock.router,
    purchase_orders.router,
    transactions.router,
    dashboard.router,
):
    app.include_router(router)


@app.get("/", tags=["health"])
def root() -> dict[str, str]:
    return {"message": "Inventory API is running"}


@app.middleware("http")
async def request_context(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
    token = request_id_var.set(request_id)
    started = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception:
        logger.exception("%s %s failed", request.method, request.url.path)
        raise
    finally:
        request_id_var.reset(token)
    response.headers["X-Request-ID"] = request_id
    logger.info(
        "%s %s %s %.3fms",
        request.method,
        request.url.path,
        response.status_code,
        (time.perf_counter() - started) * 1000,
    )
    return response


@app.get("/health", tags=["health"])
def health() -> dict[str, str]:
    with SessionLocal() as session:
        session.execute(text("SELECT 1"))
    return {"status": "ok"}
