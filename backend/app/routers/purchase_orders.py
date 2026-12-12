from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.inventory import (
    PurchaseOrderCreate,
    PurchaseOrderRead,
    PurchaseOrderStatus,
)
from app.services import inventory

router = APIRouter(prefix="/api/purchase-orders", tags=["purchase orders"])


@router.get("", response_model=list[PurchaseOrderRead])
def list_purchase_orders(session: Session = Depends(get_db)) -> list[PurchaseOrderRead]:
    return inventory.list_purchase_orders(session)


@router.get("/{order_id}", response_model=PurchaseOrderRead)
def get_purchase_order(order_id: int, session: Session = Depends(get_db)) -> PurchaseOrderRead:
    return inventory.get_purchase_order(session, order_id)


@router.post("", response_model=PurchaseOrderRead, status_code=status.HTTP_201_CREATED)
def create_purchase_order(
    request: PurchaseOrderCreate, session: Session = Depends(get_db)
) -> PurchaseOrderRead:
    return inventory.create_purchase_order(session, request)


@router.post("/{order_id}/receive", response_model=PurchaseOrderRead)
def receive_purchase_order(order_id: int, session: Session = Depends(get_db)) -> PurchaseOrderRead:
    return inventory.receive_purchase_order(session, order_id)


@router.patch("/{order_id}/status", response_model=PurchaseOrderRead)
def change_purchase_order_status(
    order_id: int,
    request: PurchaseOrderStatus,
    session: Session = Depends(get_db),
) -> PurchaseOrderRead:
    return inventory.change_purchase_order_status(session, order_id, request)


@router.delete("/{order_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_purchase_order(order_id: int, session: Session = Depends(get_db)) -> Response:
    inventory.delete_purchase_order(session, order_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
