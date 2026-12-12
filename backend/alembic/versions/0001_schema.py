"""Create the inventory schema and vector index.

Revision ID: 0001_schema
Revises:
"""

import sqlalchemy as sa
from pgvector.sqlalchemy import Vector

from alembic import op

revision = "0001_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    op.create_table(
        "category",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("name", sa.String(100), nullable=False, unique=True),
    )
    op.create_table(
        "supplier",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("name", sa.String(150), nullable=False),
        sa.Column("email", sa.String(150), unique=True),
        sa.Column("phone", sa.String(30)),
        sa.Column("address", sa.String(255)),
        sa.Column("active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
    )
    op.create_table(
        "product",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("sku", sa.String(50), nullable=False, unique=True),
        sa.Column("name", sa.String(150), nullable=False),
        sa.Column("description", sa.Text()),
        sa.Column("category_id", sa.BigInteger(), sa.ForeignKey("category.id"), nullable=False),
        sa.Column("unit", sa.String(20), nullable=False, server_default="pcs"),
        sa.Column("unit_price", sa.Numeric(12, 2), nullable=False),
        sa.Column("reorder_level", sa.Integer(), nullable=False, server_default="10"),
        sa.Column("current_stock", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("version", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.CheckConstraint("unit_price >= 0", name="ck_product_unit_price"),
        sa.CheckConstraint("reorder_level >= 0", name="ck_product_reorder_level"),
        sa.CheckConstraint("current_stock >= 0", name="ck_product_current_stock"),
    )
    op.create_table(
        "product_supplier",
        sa.Column("product_id", sa.BigInteger(), sa.ForeignKey("product.id"), primary_key=True),
        sa.Column("supplier_id", sa.BigInteger(), sa.ForeignKey("supplier.id"), primary_key=True),
        sa.Column("supplier_price", sa.Numeric(12, 2)),
        sa.CheckConstraint(
            "supplier_price IS NULL OR supplier_price >= 0",
            name="ck_product_supplier_price",
        ),
    )
    op.create_table(
        "purchase_order",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("supplier_id", sa.BigInteger(), sa.ForeignKey("supplier.id"), nullable=False),
        sa.Column("status", sa.String(20), nullable=False, server_default="DRAFT"),
        sa.Column("order_date", sa.Date(), nullable=False, server_default=sa.func.current_date()),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.CheckConstraint(
            "status IN ('DRAFT', 'ORDERED', 'RECEIVED', 'CANCELLED')",
            name="ck_purchase_order_status",
        ),
    )
    op.create_table(
        "purchase_order_item",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column(
            "purchase_order_id",
            sa.BigInteger(),
            sa.ForeignKey("purchase_order.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("product_id", sa.BigInteger(), sa.ForeignKey("product.id"), nullable=False),
        sa.Column("quantity", sa.Integer(), nullable=False),
        sa.Column("unit_cost", sa.Numeric(12, 2), nullable=False),
        sa.CheckConstraint("quantity > 0", name="ck_purchase_order_item_quantity"),
        sa.CheckConstraint("unit_cost >= 0", name="ck_purchase_order_item_unit_cost"),
    )
    op.create_table(
        "stock_transaction",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("product_id", sa.BigInteger(), sa.ForeignKey("product.id"), nullable=False),
        sa.Column("type", sa.String(20), nullable=False),
        sa.Column("quantity", sa.Integer(), nullable=False),
        sa.Column("stock_after", sa.Integer(), nullable=False),
        sa.Column("purchase_order_id", sa.BigInteger(), sa.ForeignKey("purchase_order.id")),
        sa.Column("reference", sa.String(100)),
        sa.Column("note", sa.String(255)),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.CheckConstraint(
            "type IN ('RECEIPT', 'ISSUE', 'ADJUSTMENT')",
            name="ck_stock_transaction_type",
        ),
        sa.CheckConstraint("quantity > 0", name="ck_stock_transaction_quantity"),
        sa.CheckConstraint("stock_after >= 0", name="ck_stock_transaction_stock_after"),
    )
    op.create_table(
        "embedding_chunk",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("source", sa.String(255), nullable=False),
        sa.Column("embedding", Vector(384), nullable=False),
    )
    op.execute("CREATE INDEX idx_product_name ON product (lower(name))")
    op.create_index("idx_product_category", "product", ["category_id"])
    op.create_index("idx_po_supplier", "purchase_order", ["supplier_id"])
    op.execute(
        "CREATE INDEX idx_stocktx_product_date ON stock_transaction (product_id, created_at DESC)"
    )
    op.execute(
        "CREATE INDEX idx_embedding_chunk_hnsw "
        "ON embedding_chunk USING hnsw (embedding vector_cosine_ops)"
    )


def downgrade() -> None:
    op.drop_table("embedding_chunk")
    op.drop_table("stock_transaction")
    op.drop_table("purchase_order_item")
    op.drop_table("purchase_order")
    op.drop_table("product_supplier")
    op.drop_table("product")
    op.drop_table("supplier")
    op.drop_table("category")
