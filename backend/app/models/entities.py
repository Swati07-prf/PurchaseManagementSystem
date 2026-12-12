from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Table,
    Text,
    func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


product_supplier = Table(
    "product_supplier",
    Base.metadata,
    Column("product_id", BigInteger, ForeignKey("product.id"), primary_key=True),
    Column("supplier_id", BigInteger, ForeignKey("supplier.id"), primary_key=True),
    Column("supplier_price", Numeric(12, 2)),
    CheckConstraint("supplier_price IS NULL OR supplier_price >= 0"),
)


class Category(Base):
    __tablename__ = "category"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    products: Mapped[list["Product"]] = relationship(back_populates="category")


class Supplier(Base):
    __tablename__ = "supplier"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    email: Mapped[str | None] = mapped_column(String(150), unique=True)
    phone: Mapped[str | None] = mapped_column(String(30))
    address: Mapped[str | None] = mapped_column(String(255))
    active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default="true"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    products: Mapped[list["Product"]] = relationship(
        secondary=product_supplier, back_populates="suppliers"
    )
    purchase_orders: Mapped[list["PurchaseOrder"]] = relationship(back_populates="supplier")


class Product(Base):
    __tablename__ = "product"
    __table_args__ = (
        CheckConstraint("unit_price >= 0"),
        CheckConstraint("reorder_level >= 0"),
        CheckConstraint("current_stock >= 0"),
        Index("idx_product_category", "category_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    sku: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    category_id: Mapped[int] = mapped_column(ForeignKey("category.id"), nullable=False)
    unit: Mapped[str] = mapped_column(
        String(20), nullable=False, default="pcs", server_default="pcs"
    )
    unit_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    reorder_level: Mapped[int] = mapped_column(
        Integer, nullable=False, default=10, server_default="10"
    )
    current_stock: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, server_default="0"
    )
    version: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0, server_default="0")
    active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default="true"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    category: Mapped[Category] = relationship(back_populates="products")
    suppliers: Mapped[list[Supplier]] = relationship(
        secondary=product_supplier, back_populates="products"
    )
    purchase_order_items: Mapped[list["PurchaseOrderItem"]] = relationship(back_populates="product")
    transactions: Mapped[list["StockTransaction"]] = relationship(back_populates="product")


Index("idx_product_name", func.lower(Product.name))


class PurchaseOrder(Base):
    __tablename__ = "purchase_order"
    __table_args__ = (
        CheckConstraint("status IN ('DRAFT', 'ORDERED', 'RECEIVED', 'CANCELLED')"),
        Index("idx_po_supplier", "supplier_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    supplier_id: Mapped[int] = mapped_column(ForeignKey("supplier.id"), nullable=False)
    status: Mapped[str] = mapped_column(
        String(20), nullable=False, default="DRAFT", server_default="DRAFT"
    )
    order_date: Mapped[date] = mapped_column(
        Date, nullable=False, server_default=func.current_date()
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    supplier: Mapped[Supplier] = relationship(back_populates="purchase_orders")
    items: Mapped[list["PurchaseOrderItem"]] = relationship(
        back_populates="purchase_order", cascade="all, delete-orphan"
    )
    transactions: Mapped[list["StockTransaction"]] = relationship(back_populates="purchase_order")


class PurchaseOrderItem(Base):
    __tablename__ = "purchase_order_item"
    __table_args__ = (
        CheckConstraint("quantity > 0"),
        CheckConstraint("unit_cost >= 0"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    purchase_order_id: Mapped[int] = mapped_column(
        ForeignKey("purchase_order.id", ondelete="CASCADE"), nullable=False
    )
    product_id: Mapped[int] = mapped_column(ForeignKey("product.id"), nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    unit_cost: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    purchase_order: Mapped[PurchaseOrder] = relationship(back_populates="items")
    product: Mapped[Product] = relationship(back_populates="purchase_order_items")


class StockTransaction(Base):
    __tablename__ = "stock_transaction"
    __table_args__ = (
        CheckConstraint("type IN ('RECEIPT', 'ISSUE', 'ADJUSTMENT')"),
        CheckConstraint("quantity > 0"),
        CheckConstraint("stock_after >= 0"),
        Index("idx_stocktx_product_date", "product_id", "created_at"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("product.id"), nullable=False)
    type: Mapped[str] = mapped_column(String(20), nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    stock_after: Mapped[int] = mapped_column(Integer, nullable=False)
    purchase_order_id: Mapped[int | None] = mapped_column(ForeignKey("purchase_order.id"))
    reference: Mapped[str | None] = mapped_column(String(100))
    note: Mapped[str | None] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    product: Mapped[Product] = relationship(back_populates="transactions")
    purchase_order: Mapped[PurchaseOrder | None] = relationship(back_populates="transactions")
