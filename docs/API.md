# API

The API root is `http://localhost:8000`; interactive OpenAPI documentation is at `/docs`. Request and response JSON use snake_case. The frontend converts its camelCase form fields at the shared HTTP client.

## Routes

| Method | Path | Purpose |
|---|---|---|
| GET, POST | `/api/categories` | List and create categories |
| GET, PUT, DELETE | `/api/categories/{category_id}` | Read, update, and delete a category |
| GET, POST | `/api/suppliers` | List active suppliers and create one |
| GET, PUT, DELETE | `/api/suppliers/{supplier_id}` | Read, update, and soft-delete a supplier |
| GET, POST | `/api/products` | Search products and create one |
| GET, PUT, DELETE | `/api/products/{product_id}` | Read, update, and soft-delete a product |
| POST | `/api/stock/receipt` | Add stock and write a receipt ledger entry |
| POST | `/api/stock/issue` | Remove stock; returns 409 if stock would become negative |
| POST | `/api/stock/adjust` | Apply a non-zero signed adjustment |
| GET | `/api/transactions` | Filter and page through the stock ledger |
| GET, POST | `/api/purchase-orders` | List and create purchase orders |
| POST | `/api/purchase-orders/{order_id}/receive` | Atomically receive an order |
| PATCH | `/api/purchase-orders/{order_id}/status` | Change an allowed order state |
| DELETE | `/api/purchase-orders/{order_id}` | Delete a draft order |
| GET | `/api/dashboard/summary` | Product, supplier, stock-value, low-stock, and open-order metrics |
| GET | `/api/dashboard/low-stock` | Products at or below reorder level |
| GET | `/api/dashboard/recent-transactions` | Most recent stock movements |
| GET | `/api/dashboard/stock-by-category` | Total units grouped by category |
| GET | `/health` | Check API and database connectivity |

## Product search and pagination

`GET /api/products` accepts `q` (case-insensitive name/SKU), `category_id`, `supplier_id`, `low_stock`, `page`, `size`, and `sort`. Supported sort fields are `name`, `sku`, `unit_price`, `current_stock`, and `created_at`; append `,desc` for descending order. The response is `{ "items": [], "total": 0, "page": 1, "size": 20 }`.

`GET /api/transactions` accepts `product_id`, `type`, `date_from`, `date_to`, `page`, and `size`. The frontend-compatible `transaction_type` query alias is also accepted.

## Examples

Create a product:

```json
{
  "sku": "OFFICE-101",
  "name": "Desk lamp",
  "category_id": 1,
  "unit": "pcs",
  "unit_price": 24.50,
  "reorder_level": 5,
  "current_stock": 2,
  "supplier_ids": [1]
}
```

Receive stock:

```json
{
  "product_id": 1,
  "quantity": 8,
  "reference": "DELIVERY-2025-01",
  "note": "Supplier delivery"
}
```

Adjustments use a signed, non-zero `quantity`; positive values increase stock and negative values decrease it. Receipt and issue quantities must be positive.

## Errors

All errors use this shape:

```json
{
  "timestamp": "2025-01-01T10:00:00+00:00",
  "status": 409,
  "error": "INSUFFICIENT_STOCK",
  "message": "Insufficient stock. Available: 5",
  "path": "/api/stock/issue",
  "field_errors": []
}
```

Validation errors return 400 with `field_errors`; missing resources return 404; duplicate or insufficient-stock conflicts return 409; invalid state transitions return 422.

