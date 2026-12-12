from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.inventory import PageResponse, StockTransactionRead
from app.services import inventory

router = APIRouter(prefix="/api/transactions", tags=["transactions"])


@router.get("", response_model=PageResponse[StockTransactionRead])
def list_transactions(
    product_id: int | None = Query(default=None, gt=0),
    transaction_type: str | None = None,
    movement_type: str | None = Query(default=None, alias="type"),
    date_from: date | None = None,
    date_to: date | None = None,
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    session: Session = Depends(get_db),
) -> PageResponse[StockTransactionRead]:
    if date_from and date_to and date_from > date_to:
        from app.core.exceptions import AppError

        raise AppError(400, "VALIDATION_ERROR", "date_from must not be after date_to")
    return inventory.list_transactions(
        session,
        product_id=product_id,
        transaction_type=movement_type or transaction_type,
        date_from=date_from,
        date_to=date_to,
        page=page,
        size=size,
    )
