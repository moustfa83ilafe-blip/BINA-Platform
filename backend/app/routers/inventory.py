
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.database import get_db
from app.models import InventoryItem
from app.schemas.inventory import (
    InventoryItemCreate,
    InventoryItemResponse
)

router = APIRouter(
    prefix="/inventory",
    tags=["Inventory"]
)


@router.post(
    "/",
    response_model=InventoryItemResponse,
    status_code=201
)
def create_inventory_item(
    data: InventoryItemCreate,
    db: Session = Depends(get_db)
):
    existing = db.query(InventoryItem).filter(
        InventoryItem.organization_id == data.organization_id,
        InventoryItem.item_code == data.item_code
    ).first()

    if existing is not None:
        raise HTTPException(
            status_code=409,
            detail="Item code already exists in this organization"
        )

    item = InventoryItem(**data.model_dump())

    db.add(item)

    try:
        db.commit()
        db.refresh(item)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail=(
                "Item code already exists or "
                "organization relationship is invalid"
            )
        )

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Database error while creating inventory item"
        )

    return item


@router.get(
    "/",
    response_model=list[InventoryItemResponse]
)
def get_inventory(
    organization_id: UUID,
    db: Session = Depends(get_db)
):
    return db.query(InventoryItem).filter(
        InventoryItem.organization_id == organization_id
    ).order_by(
        InventoryItem.created_at.desc()
    ).all()


@router.get(
    "/{item_id}",
    response_model=InventoryItemResponse
)
def get_inventory_item(
    item_id: UUID,
    organization_id: UUID,
    db: Session = Depends(get_db)
):
    item = db.query(InventoryItem).filter(
        InventoryItem.id == item_id,
        InventoryItem.organization_id == organization_id
    ).first()

    if item is None:
        raise HTTPException(
            status_code=404,
            detail="Inventory item not found"
        )

    return item
