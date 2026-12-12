from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.inventory import PageResponse, ProductCreate, ProductRead, ProductUpdate
from app.services import inventory

router = APIRouter(prefix="/api/products", tags=["products"])


@router.get("", response_model=PageResponse[ProductRead])
def list_products(
    q: str | None = None,
    category_id: int | None = Query(default=None, gt=0),
    supplier_id: int | None = Query(default=None, gt=0),
    low_stock: bool = False,
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    sort: str = "name",
    session: Session = Depends(get_db),
) -> PageResponse[ProductRead]:
    return inventory.list_products(
        session,
        q=q,
        category_id=category_id,
        supplier_id=supplier_id,
        low_stock=low_stock,
        page=page,
        size=size,
        sort=sort,
    )


@router.get("/{product_id}", response_model=ProductRead)
def get_product(product_id: int, session: Session = Depends(get_db)) -> ProductRead:
    return inventory.get_product(session, product_id)


@router.post("", response_model=ProductRead, status_code=status.HTTP_201_CREATED)
def create_product(request: ProductCreate, session: Session = Depends(get_db)) -> ProductRead:
    return inventory.create_product(session, request)


@router.put("/{product_id}", response_model=ProductRead)
def update_product(
    product_id: int, request: ProductUpdate, session: Session = Depends(get_db)
) -> ProductRead:
    return inventory.update_product(session, product_id, request)


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(product_id: int, session: Session = Depends(get_db)) -> Response:
    inventory.delete_product(session, product_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
