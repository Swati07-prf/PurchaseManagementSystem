from fastapi.testclient import TestClient


def test_validation_and_not_found_use_standard_error_shape(client: TestClient) -> None:
    invalid = client.post(
        "/api/products",
        json={
            "sku": "",
            "name": "Invalid item",
            "category_id": 1,
            "unit_price": -1,
        },
    )
    missing = client.get("/api/products/99999999")

    assert invalid.status_code == 400
    assert invalid.json()["error"] == "VALIDATION_ERROR"
    assert invalid.json()["field_errors"]
    assert missing.status_code == 404
    assert missing.json()["error"] == "NOT_FOUND"


def test_assistant_endpoints_are_removed(client: TestClient) -> None:
    ask = client.post("/api/assistant/ask", json={"question": "What is in stock?"})
    reindex = client.post("/api/assistant/reindex")

    assert ask.status_code == 404
    assert reindex.status_code == 404


def test_dashboard_summary_and_categories_use_seeded_data(client: TestClient) -> None:
    summary = client.get("/api/dashboard/summary")
    low_stock = client.get("/api/dashboard/low-stock")
    categories = client.get("/api/dashboard/stock-by-category")

    assert summary.status_code == 200
    assert summary.json()["total_products"] == 9
    assert summary.json()["total_suppliers"] == 3
    assert summary.json()["low_stock_count"] >= 3
    assert len(low_stock.json()) >= 3
    assert {row["category"] for row in categories.json()} == {
        "Electronics",
        "Furniture",
        "Stationery",
    }


def test_issue_rejects_insufficient_stock_without_mutating_product(client: TestClient) -> None:
    product = client.get("/api/products/2").json()

    response = client.post(
        "/api/stock/issue",
        json={"product_id": product["id"], "quantity": product["current_stock"] + 1},
    )

    assert response.status_code == 409
    assert response.json()["error"] == "INSUFFICIENT_STOCK"
    assert client.get(f"/api/products/{product['id']}").json()["current_stock"] == 8
