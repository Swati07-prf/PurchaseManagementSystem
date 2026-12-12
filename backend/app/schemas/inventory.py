from datetime import date, datetime
from decimal import Decimal
from typing import Generic, TypeVar

from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator

T = TypeVar("T")


class Schema(BaseModel):
    model_config = ConfigDict(from_attributes=True, str_strip_whitespace=True)


class CategoryCreate(Schema):
    name: str = Field(min_length=1, max_length=100)


class CategoryRead(Schema):
    id: int
    name: str


class SupplierCreate(Schema):
    name: str = Field(min_length=1, max_length=150)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=30)
    address: str | None = Field(default=None, max_length=255)


class SupplierRead(Schema):
    id: int
    name: str
    email: str | None
    phone: str | None
    address: str | None
    active: bool


class ProductCreate(Schema):
    sku: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=1, max_length=150)
    description: str | None = Field(default=None, max_length=5000)
    category_id: int = Field(gt=0)
    unit: str = Field(default="pcs", min_length=1, max_length=20)
    unit_price: Decimal = Field(ge=0, max_digits=12, decimal_places=2)
    reorder_level: int = Field(default=10, ge=0)
    current_stock: int = Field(default=0, ge=0)
    supplier_ids: list[int] = Field(default_factory=list)


class ProductUpdate(ProductCreate):
    current_stock: int = Field(default=0, ge=0)


class ProductRead(Schema):
    id: int
    sku: str
    name: str
    description: str | None
    category_id: int
    category_name: str
    unit: str
    unit_price: Decimal
    reorder_level: int
    current_stock: int
    active: bool
    suppliers: list[SupplierRead]


class PageResponse(BaseModel, Generic[T]):
    items: list[T]
    total: int
    page: int
    size: int


class StockMovement(Schema):
    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0)
    reference: str | None = Field(default=None, max_length=100)
    note: str | None = Field(default=None, max_length=255)
    purchase_order_id: int | None = Field(default=None, gt=0)


class StockAdjustment(Schema):
    product_id: int = Field(gt=0)
    quantity: int
    reference: str | None = Field(default=None, max_length=100)
    note: str | None = Field(default=None, max_length=255)

    @model_validator(mode="after")
    def quantity_must_be_nonzero(self) -> "StockAdjustment":
        if self.quantity == 0:
            raise ValueError("Adjustment quantity must be non-zero")
        return self


class StockTransactionRead(Schema):
    id: int
    product_id: int
    product_name: str
    type: str
    quantity: int
    stock_after: int
    purchase_order_id: int | None
    reference: str | None
    note: str | None
    created_at: datetime


class PurchaseOrderItemCreate(Schema):
    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0)
    unit_cost: Decimal = Field(ge=0, max_digits=12, decimal_places=2)


class PurchaseOrderCreate(Schema):
    supplier_id: int = Field(gt=0)
    order_date: date
    items: list[PurchaseOrderItemCreate] = Field(min_length=1)


class PurchaseOrderItemRead(Schema):
    id: int
    product_id: int
    product_name: str
    quantity: int
    unit_cost: Decimal


class PurchaseOrderRead(Schema):
    id: int
    supplier_id: int
    supplier_name: str
    status: str
    order_date: date
    items: list[PurchaseOrderItemRead]


class PurchaseOrderStatus(Schema):
    status: str = Field(min_length=1, max_length=20)
