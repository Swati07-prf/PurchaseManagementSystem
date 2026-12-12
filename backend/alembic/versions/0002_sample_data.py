"""Load the original inventory sample data.

Revision ID: 0002_sample_data
Revises: 0001_schema
"""

from datetime import date

import sqlalchemy as sa

from alembic import op

revision = "0002_sample_data"
down_revision = "0001_schema"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    categories = sa.table(
        "category",
        sa.column("id", sa.BigInteger()),
        sa.column("name", sa.String()),
    )
    suppliers = sa.table(
        "supplier",
        sa.column("id", sa.BigInteger()),
        sa.column("name", sa.String()),
        sa.column("email", sa.String()),
        sa.column("phone", sa.String()),
        sa.column("address", sa.String()),
    )
    products = sa.table(
        "product",
        sa.column("id", sa.BigInteger()),
        sa.column("sku", sa.String()),
        sa.column("name", sa.String()),
        sa.column("category_id", sa.BigInteger()),
        sa.column("unit", sa.String()),
        sa.column("unit_price", sa.Numeric(12, 2)),
        sa.column("reorder_level", sa.Integer()),
        sa.column("current_stock", sa.Integer()),
    )
    product_suppliers = sa.table(
        "product_supplier",
        sa.column("product_id", sa.BigInteger()),
        sa.column("supplier_id", sa.BigInteger()),
        sa.column("supplier_price", sa.Numeric(12, 2)),
    )
    orders = sa.table(
        "purchase_order",
        sa.column("id", sa.BigInteger()),
        sa.column("supplier_id", sa.BigInteger()),
        sa.column("status", sa.String()),
        sa.column("order_date", sa.Date()),
    )
    order_items = sa.table(
        "purchase_order_item",
        sa.column("id", sa.BigInteger()),
        sa.column("purchase_order_id", sa.BigInteger()),
        sa.column("product_id", sa.BigInteger()),
        sa.column("quantity", sa.Integer()),
        sa.column("unit_cost", sa.Numeric(12, 2)),
    )
    transactions = sa.table(
        "stock_transaction",
        sa.column("product_id", sa.BigInteger()),
        sa.column("type", sa.String()),
        sa.column("quantity", sa.Integer()),
        sa.column("stock_after", sa.Integer()),
        sa.column("reference", sa.String()),
        sa.column("note", sa.String()),
    )

    op.bulk_insert(
        categories,
        [
            {"id": 1, "name": "Electronics"},
            {"id": 2, "name": "Stationery"},
            {"id": 3, "name": "Furniture"},
        ],
    )
    op.bulk_insert(
        suppliers,
        [
            {
                "id": 1,
                "name": "TechSource Pvt Ltd",
                "email": "sales@techsource.in",
                "phone": "9000000001",
                "address": "Hyderabad",
            },
            {
                "id": 2,
                "name": "OfficeMart",
                "email": "hello@officemart.in",
                "phone": "9000000002",
                "address": "Secunderabad",
            },
            {
                "id": 3,
                "name": "Urban Furnishers",
                "email": "contact@urbanfurn.in",
                "phone": "9000000003",
                "address": "Bengaluru",
            },
        ],
    )
    op.bulk_insert(
        products,
        [
            {
                "id": 1,
                "sku": "ELEC-001",
                "name": "Wireless Mouse",
                "category_id": 1,
                "unit": "pcs",
                "unit_price": 499,
                "reorder_level": 15,
                "current_stock": 40,
            },
            {
                "id": 2,
                "sku": "ELEC-002",
                "name": "USB-C Cable 1m",
                "category_id": 1,
                "unit": "pcs",
                "unit_price": 199,
                "reorder_level": 20,
                "current_stock": 8,
            },
            {
                "id": 3,
                "sku": "STAT-001",
                "name": "A4 Paper Ream",
                "category_id": 2,
                "unit": "ream",
                "unit_price": 320,
                "reorder_level": 25,
                "current_stock": 60,
            },
            {
                "id": 4,
                "sku": "STAT-002",
                "name": "Ball Pen Box (10)",
                "category_id": 2,
                "unit": "box",
                "unit_price": 90,
                "reorder_level": 10,
                "current_stock": 5,
            },
            {
                "id": 5,
                "sku": "FURN-001",
                "name": "Ergonomic Chair",
                "category_id": 3,
                "unit": "pcs",
                "unit_price": 6500,
                "reorder_level": 3,
                "current_stock": 12,
            },
            {
                "id": 6,
                "sku": "ELEC-003",
                "name": "Mechanical Keyboard",
                "category_id": 1,
                "unit": "pcs",
                "unit_price": 2200,
                "reorder_level": 8,
                "current_stock": 6,
            },
            {
                "id": 7,
                "sku": "STAT-003",
                "name": "Stapler",
                "category_id": 2,
                "unit": "pcs",
                "unit_price": 180,
                "reorder_level": 12,
                "current_stock": 3,
            },
            {
                "id": 8,
                "sku": "FURN-002",
                "name": "Office Desk",
                "category_id": 3,
                "unit": "pcs",
                "unit_price": 8500,
                "reorder_level": 4,
                "current_stock": 2,
            },
            {
                "id": 9,
                "sku": "ELEC-004",
                "name": "27-inch Monitor",
                "category_id": 1,
                "unit": "pcs",
                "unit_price": 12500,
                "reorder_level": 5,
                "current_stock": 18,
            },
        ],
    )
    op.bulk_insert(
        product_suppliers,
        [
            {"product_id": 1, "supplier_id": 1, "supplier_price": 420},
            {"product_id": 2, "supplier_id": 1, "supplier_price": 150},
            {"product_id": 3, "supplier_id": 2, "supplier_price": 280},
            {"product_id": 4, "supplier_id": 2, "supplier_price": 70},
            {"product_id": 5, "supplier_id": 3, "supplier_price": 5800},
            {"product_id": 6, "supplier_id": 1, "supplier_price": 1900},
            {"product_id": 7, "supplier_id": 2, "supplier_price": 140},
            {"product_id": 8, "supplier_id": 3, "supplier_price": 7200},
            {"product_id": 9, "supplier_id": 1, "supplier_price": 11800},
        ],
    )
    op.bulk_insert(
        transactions,
        [
            {
                "product_id": row_id,
                "type": "RECEIPT",
                "quantity": stock,
                "stock_after": stock,
                "reference": "OPENING",
                "note": "Opening stock",
            }
            for row_id, stock in enumerate([40, 8, 60, 5, 12, 6, 3, 2, 18], start=1)
        ],
    )
    op.bulk_insert(
        orders,
        [
            {"id": 1, "supplier_id": 1, "status": "ORDERED", "order_date": date.today()},
            {"id": 2, "supplier_id": 2, "status": "DRAFT", "order_date": date.today()},
        ],
    )
    op.bulk_insert(
        order_items,
        [
            {"id": 1, "purchase_order_id": 1, "product_id": 2, "quantity": 20, "unit_cost": 150},
            {"id": 2, "purchase_order_id": 1, "product_id": 6, "quantity": 10, "unit_cost": 1900},
            {"id": 3, "purchase_order_id": 2, "product_id": 3, "quantity": 30, "unit_cost": 280},
            {"id": 4, "purchase_order_id": 2, "product_id": 4, "quantity": 20, "unit_cost": 70},
        ],
    )
    for table in (
        "category",
        "supplier",
        "product",
        "purchase_order",
        "purchase_order_item",
        "stock_transaction",
    ):
        bind.execute(
            sa.text(
                f"SELECT setval(pg_get_serial_sequence('{table}', 'id'), "
                f"COALESCE((SELECT MAX(id) FROM {table}), 1), true)"
            )
        )


def downgrade() -> None:
    op.execute("DELETE FROM purchase_order_item WHERE purchase_order_id IN (1, 2)")
    op.execute("DELETE FROM stock_transaction WHERE reference = 'OPENING'")
    op.execute("DELETE FROM purchase_order WHERE id IN (1, 2)")
    op.execute("DELETE FROM product_supplier WHERE product_id BETWEEN 1 AND 9")
    op.execute("DELETE FROM product WHERE id BETWEEN 1 AND 9")
    op.execute("DELETE FROM supplier WHERE id BETWEEN 1 AND 3")
    op.execute("DELETE FROM category WHERE id BETWEEN 1 AND 3")
