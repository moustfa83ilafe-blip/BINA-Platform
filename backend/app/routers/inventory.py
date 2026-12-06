
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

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


@router.post("/", response_model=InventoryItemResponse)
def create_inventory_item(
    data: InventoryItemCreate,
    db: Session = Depends(get_db)
):
    existing = db.query(InventoryItem).filter(
        InventoryItem.item_code == data.item_code
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Item code already exists"
        )

    item = InventoryItem(**data.model_dump())

    db.add(item)
    db.commit()
    db.refresh(item)

    return item


@router.get("/", response_model=list[InventoryItemResponse])
def get_inventory(
    db: Session = Depends(get_db)
):
    return db.query(InventoryItem).all()


@router.get("/{item_id}", response_model=InventoryItemResponse)
def get_inventory_item(
    item_id: UUID,
    db: Session = Depends(get_db)
):
    item = db.query(InventoryItem).filter(
        InventoryItem.id == item_id
    ).first()

    if not item:
        raise HTTPException(
            status_code=404,
            detail="Inventory item not found"
        )

    return item
