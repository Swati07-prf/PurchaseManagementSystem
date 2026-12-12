from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.inventory import (
    StockAdjustment,
    StockMovement,
    StockTransactionRead,
)
from app.services import inventory

router = APIRouter(prefix="/api/stock", tags=["stock"])


@router.post("/receipt", response_model=StockTransactionRead)
def receive_stock(
    request: StockMovement, session: Session = Depends(get_db)
) -> StockTransactionRead:
    return inventory.receipt(session, request)


@router.post("/issue", response_model=StockTransactionRead)
def issue_stock(request: StockMovement, session: Session = Depends(get_db)) -> StockTransactionRead:
    return inventory.issue(session, request)


@router.post("/adjust", response_model=StockTransactionRead)
def adjust_stock(
    request: StockAdjustment, session: Session = Depends(get_db)
) -> StockTransactionRead:
    return inventory.adjust(session, request)
