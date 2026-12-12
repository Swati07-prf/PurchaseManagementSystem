# Database

PostgreSQL 16 is defined in the root Compose file. The schema is created by `backend/alembic/versions/0001_schema.py`; sample data is loaded by `0002_sample_data.py`. Revision `0003_remove_assistant_embeddings.py` removes the retired assistant's generated embedding table. The application does not create tables at runtime.

## Tables and relationships

| Table | Purpose |
|---|---|
| `category` | Product classification |
| `supplier` | Supplier identity and contact information |
| `product` | SKU, category, price, reorder point, current stock, active state |
| `product_supplier` | Product/supplier many-to-many link and supplier price |
| `purchase_order` | Supplier order header and lifecycle state |
| `purchase_order_item` | Product, quantity, and cost for each order line |
| `stock_transaction` | Append-only receipt, issue, and adjustment ledger |

Category-to-product and supplier-to-order are one-to-many. Products and suppliers are many-to-many through `product_supplier`. A purchase order has multiple line items; products have multiple stock transactions.

## Integrity and indexes

- Product SKU is unique. Unit price, reorder level, and stock cannot be negative.
- Stock movement quantity must be positive; `stock_after` cannot be negative.
- Purchase-order status is limited to `DRAFT`, `ORDERED`, `RECEIVED`, and `CANCELLED`.
- Purchase-order quantities must be positive and unit costs non-negative.
- Relationships use foreign keys; product and transaction lookups are indexed.
- Product name search uses a lowercase expression index.

## Seed data

The second migration inserts three categories, three suppliers, nine products, supplier-price links, opening-stock ledger rows, and two purchase orders with line items. Several products start at or below their reorder levels.

The original schema migration enables the PostgreSQL vector extension for compatibility with existing migration history. The retired embedding table and its generated data are removed by revision 3; the extension is not used by application code.

## Test database

Tests use the separate `inventory_test` database on PostgreSQL. The test fixture rebuilds only that database's application schema before each test and applies the same Alembic revisions. No SQLite or other substitute database is used.
