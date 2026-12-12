from datetime import datetime
from typing import Any

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models import (
    Category,
    Product,
    PurchaseOrder,
    PurchaseOrderItem,
    StockTransaction,
    Supplier,
)


def categories(session: Session) -> list[Category]:
    return list(session.scalars(select(Category).order_by(Category.name)))


def category_by_id(session: Session, category_id: int) -> Category | None:
    return session.get(Category, category_id)


def category_by_name(session: Session, name: str) -> Category | None:
    return session.scalar(select(Category).where(func.lower(Category.name) == name.strip().lower()))


def suppliers(session: Session, active_only: bool = True) -> list[Supplier]:
    statement = select(Supplier)
    if active_only:
        statement = statement.where(Supplier.active.is_(True))
    return list(session.scalars(statement.order_by(Supplier.name)))


def supplier_by_id(session: Session, supplier_id: int) -> Supplier | None:
    return session.get(Supplier, supplier_id)


def product_by_id(
    session: Session,
    product_id: int,
    *,
    active_only: bool = True,
    lock: bool = False,
) -> Product | None:
    statement = select(Product).where(Product.id == product_id)
    if active_only:
        statement = statement.where(Product.active.is_(True))
    if lock:
        statement = statement.with_for_update()
    else:
        statement = statement.options(joinedload(Product.category), selectinload(Product.suppliers))
    return session.scalar(statement)


def search_products(
    session: Session,
    *,
    query: str | None,
    category_id: int | None,
    supplier_id: int | None,
    low_stock: bool,
    page: int,
    size: int,
    sort: str,
) -> tuple[list[Product], int]:
    filters: list[Any] = [Product.active.is_(True)]
    if query:
        pattern = f"%{query.strip()}%"
        filters.append(or_(Product.name.ilike(pattern), Product.sku.ilike(pattern)))
    if category_id is not None:
        filters.append(Product.category_id == category_id)
    if supplier_id is not None:
        filters.append(Product.suppliers.any(Supplier.id == supplier_id))
    if low_stock:
        filters.append(Product.current_stock <= Product.reorder_level)

    sort_fields = {
        "name": Product.name,
        "sku": Product.sku,
        "unit_price": Product.unit_price,
        "current_stock": Product.current_stock,
        "created_at": Product.created_at,
    }
    key, _, direction = sort.partition(",")
    sort_column = sort_fields[key if key in sort_fields else "name"]
    order = sort_column.desc() if direction.lower() == "desc" else sort_column.asc()
    base = (
        select(Product)
        .options(joinedload(Product.category), selectinload(Product.suppliers))
        .where(*filters)
    )
    total = session.scalar(select(func.count()).select_from(base.subquery())) or 0
    rows = list(
        session.scalars(
            base.order_by(order, Product.id.asc()).offset((page - 1) * size).limit(size)
        ).unique()
    )
    return rows, total


def purchase_order_by_id(
    session: Session, order_id: int, *, lock: bool = False
) -> PurchaseOrder | None:
    statement = (
        select(PurchaseOrder)
        .options(
            joinedload(PurchaseOrder.supplier),
            selectinload(PurchaseOrder.items).joinedload(PurchaseOrderItem.product),
        )
        .where(PurchaseOrder.id == order_id)
    )
    if lock:
        statement = statement.with_for_update(of=PurchaseOrder)
    return session.scalar(statement)


def purchase_orders(session: Session) -> list[PurchaseOrder]:
    return list(
        session.scalars(
            select(PurchaseOrder)
            .options(
                joinedload(PurchaseOrder.supplier),
                selectinload(PurchaseOrder.items).joinedload(PurchaseOrderItem.product),
            )
            .order_by(PurchaseOrder.id.desc())
        )
    )


def transactions(
    session: Session,
    *,
    product_id: int | None,
    transaction_type: str | None,
    date_from: datetime | None,
    date_to: datetime | None,
    page: int,
    size: int,
) -> tuple[list[StockTransaction], int]:
    filters: list[Any] = []
    if product_id is not None:
        filters.append(StockTransaction.product_id == product_id)
    if transaction_type:
        filters.append(StockTransaction.type == transaction_type.upper())
    if date_from is not None:
        filters.append(StockTransaction.created_at >= date_from)
    if date_to is not None:
        filters.append(StockTransaction.created_at < date_to)
    total = session.scalar(select(func.count(StockTransaction.id)).where(*filters)) or 0
    rows = list(
        session.scalars(
            select(StockTransaction)
            .options(joinedload(StockTransaction.product))
            .where(*filters)
            .order_by(StockTransaction.created_at.desc(), StockTransaction.id.desc())
            .offset((page - 1) * size)
            .limit(size)
        )
    )
    return rows, total


def recent_transactions(session: Session, limit: int = 10) -> list[StockTransaction]:
    return list(
        session.scalars(
            select(StockTransaction)
            .options(joinedload(StockTransaction.product))
            .order_by(StockTransaction.created_at.desc(), StockTransaction.id.desc())
            .limit(limit)
        )
    )
