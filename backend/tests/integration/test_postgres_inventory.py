from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import app


def _new_product(client: TestClient, *, stock: int = 0, reorder: int = 10) -> dict:
    response = client.post(
        "/api/products",
        json={
            "sku": f"TEST-{uuid4().hex[:12]}",
            "name": "API test item",
            "category_id": 1,
            "unit": "pcs",
            "unit_price": 4.25,
            "reorder_level": reorder,
            "current_stock": stock,
        },
    )
    assert response.status_code == 201, response.text
    return response.json()


def test_product_search_low_stock_and_pagination(client: TestClient) -> None:
    product = _new_product(client, stock=2, reorder=5)

    response = client.get(
        "/api/products",
        params={"q": product["sku"].lower(), "category_id": 1, "low_stock": "true", "size": 1},
    )

    assert response.status_code == 200
    assert response.json()["total"] == 1
    assert response.json()["items"][0]["sku"] == product["sku"]
    assert response.json()["items"][0]["current_stock"] == 2


def test_purchase_order_receive_updates_stock_and_ledger(client: TestClient) -> None:
    product = _new_product(client)
    order = client.post(
        "/api/purchase-orders",
        json={
            "supplier_id": 1,
            "order_date": "2025-01-01",
            "items": [
                {"product_id": product["id"], "quantity": 7, "unit_cost": 3.5},
                {"product_id": 2, "quantity": 2, "unit_cost": 2},
            ],
        },
    ).json()

    received = client.post(f"/api/purchase-orders/{order['id']}/receive")
    repeated = client.post(f"/api/purchase-orders/{order['id']}/receive")
    transactions = client.get(
        "/api/transactions",
        params={"product_id": product["id"], "type": "RECEIPT"},
    ).json()

    assert received.status_code == 200
    assert received.json()["status"] == "RECEIVED"
    assert client.get(f"/api/products/{product['id']}").json()["current_stock"] == 7
    assert transactions["total"] == 1
    assert transactions["items"][0]["purchase_order_id"] == order["id"]
    assert repeated.status_code == 422


def test_concurrent_issues_never_overdraw_stock(client: TestClient) -> None:
    product = _new_product(client, stock=10, reorder=0)

    def issue_one() -> int:
        with TestClient(app) as concurrent_client:
            return concurrent_client.post(
                "/api/stock/issue",
                json={"product_id": product["id"], "quantity": 1},
            ).status_code

    with ThreadPoolExecutor(max_workers=20) as executor:
        statuses = list(executor.map(lambda _: issue_one(), range(20)))

    assert statuses.count(200) == 10
    assert statuses.count(409) == 10
    assert client.get(f"/api/products/{product['id']}").json()["current_stock"] == 0
    assert (
        client.get(
            "/api/transactions",
            params={"product_id": product["id"], "transaction_type": "ISSUE"},
        ).json()["total"]
        == 10
    )
