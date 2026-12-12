from contextlib import nullcontext
from datetime import UTC, datetime
from unittest.mock import Mock

import pytest

from app.core.exceptions import AppError
from app.models import Product
from app.repositories import inventory as repository
from app.schemas.inventory import StockAdjustment, StockMovement
from app.services.stock import StockService


def _product(stock: int = 5) -> Product:
    return Product(
        id=1,
        sku="TEST-001",
        name="Test product",
        category_id=1,
        unit="pcs",
        unit_price=10,
        reorder_level=2,
        current_stock=stock,
    )


def _session_for(monkeypatch, product: Product) -> Mock:
    session = Mock()
    session.begin.return_value = nullcontext()
    session.add.side_effect = lambda transaction: (
        setattr(transaction, "id", 1),
        setattr(transaction, "created_at", datetime.now(UTC)),
    )
    monkeypatch.setattr(repository, "product_by_id", lambda *_args, **_kwargs: product)
    return session


def test_receipt_updates_stock_and_records_ledger_entry(monkeypatch) -> None:
    product = _product()
    session = _session_for(monkeypatch, product)

    transaction = StockService.receipt(
        session,
        StockMovement(product_id=product.id, quantity=3, reference="REF-1", note="Delivery"),
    )

    assert product.current_stock == 8
    assert transaction.quantity == 3
    assert transaction.stock_after == 8
    assert transaction.type == "RECEIPT"


def test_issue_decreases_stock_and_records_positive_quantity(monkeypatch) -> None:
    product = _product()
    session = _session_for(monkeypatch, product)

    transaction = StockService.issue(
        session,
        StockMovement(product_id=product.id, quantity=2, reference="REF-2", note="Sale"),
    )

    assert product.current_stock == 3
    assert transaction.quantity == 2
    assert transaction.stock_after == 3
    assert transaction.type == "ISSUE"


def test_adjustment_updates_stock_and_rejects_negative_result(monkeypatch) -> None:
    product = _product()
    session = _session_for(monkeypatch, product)

    transaction = StockService.adjust(
        session,
        StockAdjustment(product_id=product.id, quantity=-1, reference="COUNT", note="Cycle count"),
    )

    assert transaction.type == "ADJUSTMENT"
    assert product.current_stock == 4

    with pytest.raises(AppError) as error:
        StockService.issue(session, StockMovement(product_id=product.id, quantity=5))

    assert error.value.status_code == 409
    assert product.current_stock == 4
