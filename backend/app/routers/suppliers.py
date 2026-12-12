from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.inventory import SupplierCreate, SupplierRead
from app.services import inventory

router = APIRouter(prefix="/api/suppliers", tags=["suppliers"])


@router.get("", response_model=list[SupplierRead])
def list_suppliers(session: Session = Depends(get_db)) -> list[SupplierRead]:
    return inventory.list_suppliers(session)


@router.get("/{supplier_id}", response_model=SupplierRead)
def get_supplier(supplier_id: int, session: Session = Depends(get_db)) -> SupplierRead:
    return inventory.get_supplier(session, supplier_id)


@router.post("", response_model=SupplierRead, status_code=status.HTTP_201_CREATED)
def create_supplier(request: SupplierCreate, session: Session = Depends(get_db)) -> SupplierRead:
    return inventory.create_supplier(session, request)


@router.put("/{supplier_id}", response_model=SupplierRead)
def update_supplier(
    supplier_id: int, request: SupplierCreate, session: Session = Depends(get_db)
) -> SupplierRead:
    return inventory.update_supplier(session, supplier_id, request)


@router.delete("/{supplier_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_supplier(supplier_id: int, session: Session = Depends(get_db)) -> Response:
    inventory.delete_supplier(session, supplier_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
