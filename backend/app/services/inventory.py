from datetime import UTC, date, datetime, time, timedelta
from decimal import Decimal
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.exceptions import AppError
from app.models import (
    Category,
    Product,
    PurchaseOrder,
    PurchaseOrderItem,
    StockTransaction,
    Supplier,
)
from app.repositories import inventory as repository
from app.schemas.inventory import (
    CategoryCreate,
    CategoryRead,
    PageResponse,
    ProductCreate,
    ProductRead,
    ProductUpdate,
    PurchaseOrderCreate,
    PurchaseOrderItemRead,
    PurchaseOrderRead,
    PurchaseOrderStatus,
    StockTransactionRead,
    SupplierCreate,
    SupplierRead,
)
from app.services.stock import StockService


def _category_read(category: Category) -> CategoryRead:
    return CategoryRead(id=category.id, name=category.name)


def _supplier_read(supplier: Supplier) -> SupplierRead:
    return SupplierRead(
        id=supplier.id,
        name=supplier.name,
        email=supplier.email,
        phone=supplier.phone,
        address=supplier.address,
        active=supplier.active,
    )


def _product_read(product: Product) -> ProductRead:
    return ProductRead(
        id=product.id,
        sku=product.sku,
        name=product.name,
        description=product.description,
        category_id=product.category_id,
        category_name=product.category.name,
        unit=product.unit,
        unit_price=product.unit_price,
        reorder_level=product.reorder_level,
        current_stock=product.current_stock,
        active=product.active,
        suppliers=[_supplier_read(supplier) for supplier in product.suppliers],
    )


def _transaction_read(transaction: StockTransaction) -> StockTransactionRead:
    return StockTransactionRead(
        id=transaction.id,
        product_id=transaction.product_id,
        product_name=transaction.product.name,
        type=transaction.type,
        quantity=transaction.quantity,
        stock_after=transaction.stock_after,
        purchase_order_id=transaction.purchase_order_id,
        reference=transaction.reference,
        note=transaction.note,
        created_at=transaction.created_at,
    )


def _order_read(order: PurchaseOrder) -> PurchaseOrderRead:
    return PurchaseOrderRead(
        id=order.id,
        supplier_id=order.supplier_id,
        supplier_name=order.supplier.name,
        status=order.status,
        order_date=order.order_date,
        items=[
            PurchaseOrderItemRead(
                id=item.id,
                product_id=item.product_id,
                product_name=item.product.name,
                quantity=item.quantity,
                unit_cost=item.unit_cost,
            )
            for item in order.items
        ],
    )


def list_categories(session: Session) -> list[CategoryRead]:
    with session.begin():
        return [_category_read(row) for row in repository.categories(session)]


def get_category(session: Session, category_id: int) -> CategoryRead:
    with session.begin():
        category = repository.category_by_id(session, category_id)
        if category is None:
            raise AppError(404, "NOT_FOUND", "Category not found")
        return _category_read(category)


def create_category(session: Session, request: CategoryCreate) -> CategoryRead:
    with session.begin():
        if repository.category_by_name(session, request.name):
            raise AppError(409, "DUPLICATE_RESOURCE", "Category already exists")
        category = Category(name=request.name.strip())
        session.add(category)
        session.flush()
        return _category_read(category)


def update_category(session: Session, category_id: int, request: CategoryCreate) -> CategoryRead:
    with session.begin():
        category = repository.category_by_id(session, category_id)
        if category is None:
            raise AppError(404, "NOT_FOUND", "Category not found")
        duplicate = repository.category_by_name(session, request.name)
        if duplicate is not None and duplicate.id != category_id:
            raise AppError(409, "DUPLICATE_RESOURCE", "Category already exists")
        category.name = request.name.strip()
        session.flush()
        return _category_read(category)


def delete_category(session: Session, category_id: int) -> None:
    with session.begin():
        category = repository.category_by_id(session, category_id)
        if category is None:
            raise AppError(404, "NOT_FOUND", "Category not found")
        session.delete(category)


def list_suppliers(session: Session) -> list[SupplierRead]:
    with session.begin():
        return [_supplier_read(row) for row in repository.suppliers(session)]


def get_supplier(session: Session, supplier_id: int) -> SupplierRead:
    with session.begin():
        supplier = repository.supplier_by_id(session, supplier_id)
        if supplier is None:
            raise AppError(404, "NOT_FOUND", "Supplier not found")
        return _supplier_read(supplier)


def create_supplier(session: Session, request: SupplierCreate) -> SupplierRead:
    with session.begin():
        supplier = Supplier(**request.model_dump())
        session.add(supplier)
        session.flush()
        return _supplier_read(supplier)


def update_supplier(session: Session, supplier_id: int, request: SupplierCreate) -> SupplierRead:
    with session.begin():
        supplier = repository.supplier_by_id(session, supplier_id)
        if supplier is None:
            raise AppError(404, "NOT_FOUND", "Supplier not found")
        for field, value in request.model_dump().items():
            setattr(supplier, field, value)
        session.flush()
        return _supplier_read(supplier)


def delete_supplier(session: Session, supplier_id: int) -> None:
    with session.begin():
        supplier = repository.supplier_by_id(session, supplier_id)
        if supplier is None:
            raise AppError(404, "NOT_FOUND", "Supplier not found")
        supplier.active = False


def list_products(
    session: Session,
    *,
    q: str | None,
    category_id: int | None,
    supplier_id: int | None,
    low_stock: bool,
    page: int,
    size: int,
    sort: str,
) -> PageResponse[ProductRead]:
    with session.begin():
        rows, total = repository.search_products(
            session,
            query=q,
            category_id=category_id,
            supplier_id=supplier_id,
            low_stock=low_stock,
            page=page,
            size=size,
            sort=sort,
        )
        return PageResponse(
            items=[_product_read(row) for row in rows],
            total=total,
            page=page,
            size=size,
        )


def get_product(session: Session, product_id: int) -> ProductRead:
    with session.begin():
        product = repository.product_by_id(session, product_id)
        if product is None:
            raise AppError(404, "NOT_FOUND", "Product not found")
        return _product_read(product)


def _resolve_suppliers(session: Session, supplier_ids: list[int]) -> list[Supplier]:
    suppliers: list[Supplier] = []
    for supplier_id in dict.fromkeys(supplier_ids):
        supplier = repository.supplier_by_id(session, supplier_id)
        if supplier is None or not supplier.active:
            raise AppError(404, "NOT_FOUND", f"Supplier {supplier_id} not found")
        suppliers.append(supplier)
    return suppliers


def create_product(session: Session, request: ProductCreate) -> ProductRead:
    with session.begin():
        existing = session.scalar(select(Product.id).where(Product.sku == request.sku))
        if existing is not None:
            raise AppError(409, "DUPLICATE_RESOURCE", "SKU already exists")
        category = repository.category_by_id(session, request.category_id)
        if category is None:
            raise AppError(404, "NOT_FOUND", "Category not found")
        product = Product(
            sku=request.sku.strip(),
            name=request.name.strip(),
            description=request.description,
            category=category,
            unit=request.unit.strip(),
            unit_price=request.unit_price,
            reorder_level=request.reorder_level,
            current_stock=0,
            suppliers=_resolve_suppliers(session, request.supplier_ids),
        )
        session.add(product)
        session.flush()
        if request.current_stock:
            StockService.record_known_product(
                session,
                product,
                request.current_stock,
                "RECEIPT",
                "OPENING",
                "Opening stock",
            )
        return _product_read(product)


def update_product(session: Session, product_id: int, request: ProductUpdate) -> ProductRead:
    with session.begin():
        product = repository.product_by_id(session, product_id)
        if product is None:
            raise AppError(404, "NOT_FOUND", "Product not found")
        if product.sku != request.sku:
            duplicate = session.scalar(select(Product.id).where(Product.sku == request.sku))
            if duplicate is not None:
                raise AppError(409, "DUPLICATE_RESOURCE", "SKU already exists")
        category = repository.category_by_id(session, request.category_id)
        if category is None:
            raise AppError(404, "NOT_FOUND", "Category not found")
        product.sku = request.sku.strip()
        product.name = request.name.strip()
        product.description = request.description
        product.category = category
        product.unit = request.unit.strip()
        product.unit_price = request.unit_price
        product.reorder_level = request.reorder_level
        product.suppliers = _resolve_suppliers(session, request.supplier_ids)
        session.flush()
        return _product_read(product)


def delete_product(session: Session, product_id: int) -> None:
    with session.begin():
        product = repository.product_by_id(session, product_id)
        if product is None:
            raise AppError(404, "NOT_FOUND", "Product not found")
        product.active = False


def receipt(session: Session, request: Any) -> StockTransactionRead:
    return StockService.receipt(session, request)


def issue(session: Session, request: Any) -> StockTransactionRead:
    return StockService.issue(session, request)


def adjust(session: Session, request: Any) -> StockTransactionRead:
    return StockService.adjust(session, request)


def list_purchase_orders(session: Session) -> list[PurchaseOrderRead]:
    with session.begin():
        return [_order_read(row) for row in repository.purchase_orders(session)]


def get_purchase_order(session: Session, order_id: int) -> PurchaseOrderRead:
    with session.begin():
        order = repository.purchase_order_by_id(session, order_id)
        if order is None:
            raise AppError(404, "NOT_FOUND", "Purchase order not found")
        return _order_read(order)


def create_purchase_order(session: Session, request: PurchaseOrderCreate) -> PurchaseOrderRead:
    with session.begin():
        supplier = repository.supplier_by_id(session, request.supplier_id)
        if supplier is None or not supplier.active:
            raise AppError(404, "NOT_FOUND", "Supplier not found")
        order = PurchaseOrder(
            supplier=supplier,
            status="DRAFT",
            order_date=request.order_date,
        )
        for item_request in request.items:
            product = repository.product_by_id(session, item_request.product_id)
            if product is None:
                raise AppError(404, "NOT_FOUND", f"Product {item_request.product_id} not found")
            order.items.append(
                PurchaseOrderItem(
                    product=product,
                    quantity=item_request.quantity,
                    unit_cost=item_request.unit_cost,
                )
            )
        session.add(order)
        session.flush()
        return _order_read(order)


def receive_purchase_order(session: Session, order_id: int) -> PurchaseOrderRead:
    with session.begin():
        order = repository.purchase_order_by_id(session, order_id, lock=True)
        if order is None:
            raise AppError(404, "NOT_FOUND", "Purchase order not found")
        if order.status == "RECEIVED":
            raise AppError(422, "INVALID_STATE", "Purchase order already received")
        if order.status == "CANCELLED":
            raise AppError(422, "INVALID_STATE", "Cancelled purchase order cannot be received")
        for item in sorted(order.items, key=lambda row: row.product_id):
            product = repository.product_by_id(
                session, item.product_id, active_only=True, lock=True
            )
            if product is None:
                raise AppError(404, "NOT_FOUND", f"Product {item.product_id} not found")
            StockService.record_known_product(
                session,
                product,
                item.quantity,
                "RECEIPT",
                f"PO-{order.id}",
                f"Received purchase order {order.id}",
            ).purchase_order = order
        order.status = "RECEIVED"
        session.flush()
        return _order_read(order)


def change_purchase_order_status(
    session: Session, order_id: int, request: PurchaseOrderStatus
) -> PurchaseOrderRead:
    target = request.status.strip().upper()
    if target == "RECEIVED":
        return receive_purchase_order(session, order_id)
    if target not in {"DRAFT", "ORDERED", "CANCELLED"}:
        raise AppError(422, "INVALID_STATE", "Invalid purchase order status")
    with session.begin():
        order = repository.purchase_order_by_id(session, order_id, lock=True)
        if order is None:
            raise AppError(404, "NOT_FOUND", "Purchase order not found")
        transitions = {
            "DRAFT": {"ORDERED", "CANCELLED"},
            "ORDERED": {"CANCELLED"},
            "RECEIVED": set(),
            "CANCELLED": set(),
        }
        if target != order.status and target not in transitions[order.status]:
            raise AppError(422, "INVALID_STATE", "Invalid purchase order state transition")
        order.status = target
        session.flush()
        return _order_read(order)


def delete_purchase_order(session: Session, order_id: int) -> None:
    with session.begin():
        order = repository.purchase_order_by_id(session, order_id, lock=True)
        if order is None:
            raise AppError(404, "NOT_FOUND", "Purchase order not found")
        if order.status != "DRAFT":
            raise AppError(422, "INVALID_STATE", "Only DRAFT purchase orders can be deleted")
        session.delete(order)


def list_transactions(
    session: Session,
    *,
    product_id: int | None,
    transaction_type: str | None,
    date_from: date | None,
    date_to: date | None,
    page: int,
    size: int,
) -> PageResponse[StockTransactionRead]:
    from_time = datetime.combine(date_from, time.min, tzinfo=UTC) if date_from is not None else None
    to_time = (
        datetime.combine(date_to + timedelta(days=1), time.min, tzinfo=UTC)
        if date_to is not None
        else None
    )
    with session.begin():
        rows, total = repository.transactions(
            session,
            product_id=product_id,
            transaction_type=transaction_type,
            date_from=from_time,
            date_to=to_time,
            page=page,
            size=size,
        )
        return PageResponse(
            items=[_transaction_read(row) for row in rows],
            total=total,
            page=page,
            size=size,
        )


def dashboard_summary(session: Session) -> dict[str, int | Decimal]:
    with session.begin():
        total_products = (
            session.scalar(select(func.count(Product.id)).where(Product.active.is_(True))) or 0
        )
        total_suppliers = (
            session.scalar(select(func.count(Supplier.id)).where(Supplier.active.is_(True))) or 0
        )
        stock_value = session.scalar(
            select(func.coalesce(func.sum(Product.unit_price * Product.current_stock), 0)).where(
                Product.active.is_(True)
            )
        ) or Decimal("0")
        low_stock_count = (
            session.scalar(
                select(func.count(Product.id)).where(
                    Product.active.is_(True), Product.current_stock <= Product.reorder_level
                )
            )
            or 0
        )
        open_purchase_orders = (
            session.scalar(
                select(func.count(PurchaseOrder.id)).where(
                    PurchaseOrder.status.in_(("DRAFT", "ORDERED"))
                )
            )
            or 0
        )
        return {
            "total_products": total_products,
            "total_suppliers": total_suppliers,
            "stock_value": stock_value,
            "low_stock_count": low_stock_count,
            "open_purchase_orders": open_purchase_orders,
        }


def dashboard_low_stock(session: Session) -> list[ProductRead]:
    return list_products(
        session,
        q=None,
        category_id=None,
        supplier_id=None,
        low_stock=True,
        page=1,
        size=100,
        sort="name",
    ).items


def dashboard_recent_transactions(session: Session) -> list[StockTransactionRead]:
    with session.begin():
        return [_transaction_read(row) for row in repository.recent_transactions(session)]


def dashboard_stock_by_category(session: Session) -> list[dict[str, int | str]]:
    with session.begin():
        rows = session.execute(
            select(
                Category.name,
                func.coalesce(func.sum(Product.current_stock), 0),
            )
            .outerjoin(Product, (Product.category_id == Category.id) & Product.active.is_(True))
            .group_by(Category.id, Category.name)
            .order_by(Category.name)
        )
        return [{"category": name, "total_stock": total} for name, total in rows]
