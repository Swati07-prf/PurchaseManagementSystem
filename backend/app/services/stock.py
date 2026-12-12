from sqlalchemy.orm import Session

from app.core.exceptions import AppError
from app.models import Product, StockTransaction
from app.repositories import inventory as repository
from app.schemas.inventory import (
    StockAdjustment,
    StockMovement,
    StockTransactionRead,
)


class StockService:
    @staticmethod
    def receipt(session: Session, request: StockMovement) -> StockTransactionRead:
        return StockService._move(
            session,
            request.product_id,
            request.quantity,
            "RECEIPT",
            request.reference,
            request.note,
            request.purchase_order_id,
        )

    @staticmethod
    def issue(session: Session, request: StockMovement) -> StockTransactionRead:
        return StockService._move(
            session,
            request.product_id,
            -request.quantity,
            "ISSUE",
            request.reference,
            request.note,
            request.purchase_order_id,
        )

    @staticmethod
    def adjust(session: Session, request: StockAdjustment) -> StockTransactionRead:
        return StockService._move(
            session,
            request.product_id,
            request.quantity,
            "ADJUSTMENT",
            request.reference,
            request.note,
            None,
        )

    @staticmethod
    def record_known_product(
        session: Session,
        product: Product,
        delta: int,
        transaction_type: str,
        reference: str,
        note: str,
    ) -> StockTransaction:
        next_stock = product.current_stock + delta
        if next_stock < 0:
            raise AppError(
                409,
                "INSUFFICIENT_STOCK",
                f"Insufficient stock. Available: {product.current_stock}",
            )
        product.current_stock = next_stock
        transaction = StockTransaction(
            product=product,
            type=transaction_type,
            quantity=abs(delta),
            stock_after=next_stock,
            reference=reference,
            note=note,
        )
        session.add(transaction)
        session.flush()
        return transaction

    @staticmethod
    def _move(
        session: Session,
        product_id: int,
        delta: int,
        transaction_type: str,
        reference: str | None,
        note: str | None,
        purchase_order_id: int | None,
    ) -> StockTransactionRead:
        with session.begin():
            product = repository.product_by_id(session, product_id, active_only=True, lock=True)
            if product is None:
                raise AppError(404, "NOT_FOUND", "Product not found")
            transaction = StockService.record_known_product(
                session,
                product,
                delta,
                transaction_type,
                reference or "",
                note or "",
            )
            transaction.reference = reference
            transaction.note = note
            if purchase_order_id is not None:
                from app.models import PurchaseOrder

                order = session.get(PurchaseOrder, purchase_order_id)
                if order is None:
                    raise AppError(404, "NOT_FOUND", "Purchase order not found")
                transaction.purchase_order = order
            session.flush()
            return StockTransactionRead(
                id=transaction.id,
                product_id=product.id,
                product_name=product.name,
                type=transaction.type,
                quantity=transaction.quantity,
                stock_after=transaction.stock_after,
                purchase_order_id=transaction.purchase_order_id,
                reference=transaction.reference,
                note=transaction.note,
                created_at=transaction.created_at,
            )
