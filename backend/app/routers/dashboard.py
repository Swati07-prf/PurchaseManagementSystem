from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.inventory import ProductRead, StockTransactionRead
from app.services import inventory

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/summary")
def summary(session: Session = Depends(get_db)) -> dict[str, int | float]:
    return inventory.dashboard_summary(session)


@router.get("/low-stock", response_model=list[ProductRead])
def low_stock(session: Session = Depends(get_db)) -> list[ProductRead]:
    return inventory.dashboard_low_stock(session)


@router.get("/recent-transactions", response_model=list[StockTransactionRead])
def recent_transactions(session: Session = Depends(get_db)) -> list[StockTransactionRead]:
    return inventory.dashboard_recent_transactions(session)


@router.get("/stock-by-category")
def stock_by_category(session: Session = Depends(get_db)) -> list[dict[str, int | str]]:
    return inventory.dashboard_stock_by_category(session)
