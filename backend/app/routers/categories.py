from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.inventory import CategoryCreate, CategoryRead
from app.services import inventory

router = APIRouter(prefix="/api/categories", tags=["categories"])


@router.get("", response_model=list[CategoryRead])
def list_categories(session: Session = Depends(get_db)) -> list[CategoryRead]:
    return inventory.list_categories(session)


@router.get("/{category_id}", response_model=CategoryRead)
def get_category(category_id: int, session: Session = Depends(get_db)) -> CategoryRead:
    return inventory.get_category(session, category_id)


@router.post("", response_model=CategoryRead, status_code=status.HTTP_201_CREATED)
def create_category(request: CategoryCreate, session: Session = Depends(get_db)) -> CategoryRead:
    return inventory.create_category(session, request)


@router.put("/{category_id}", response_model=CategoryRead)
def update_category(
    category_id: int, request: CategoryCreate, session: Session = Depends(get_db)
) -> CategoryRead:
    return inventory.update_category(session, category_id, request)


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(category_id: int, session: Session = Depends(get_db)) -> Response:
    inventory.delete_category(session, category_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
