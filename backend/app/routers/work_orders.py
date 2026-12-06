
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import WorkOrder, Building, Asset
from app.schemas.work_order import (
    WorkOrderCreate,
    WorkOrderResponse
)

router = APIRouter(
    prefix="/work-orders",
    tags=["Work Orders"]
)


@router.post("/", response_model=WorkOrderResponse)
def create_work_order(
    data: WorkOrderCreate,
    db: Session = Depends(get_db)
):
    building = db.query(Building).filter(
        Building.id == data.building_id
    ).first()

    if not building:
        raise HTTPException(404, "Building not found")

    if data.asset_id:
        asset = db.query(Asset).filter(
            Asset.id == data.asset_id,
            Asset.building_id == data.building_id
        ).first()

        if not asset:
            raise HTTPException(404, "Asset not found in building")

    work_order = WorkOrder(**data.model_dump())

    db.add(work_order)
    db.commit()
    db.refresh(work_order)

    return work_order


@router.get("/", response_model=list[WorkOrderResponse])
def get_work_orders(
    building_id: UUID = None,
    db: Session = Depends(get_db)
):
    query = db.query(WorkOrder)

    if building_id:
        query = query.filter(
            WorkOrder.building_id == building_id
        )

    return query.all()


@router.get("/{work_order_id}", response_model=WorkOrderResponse)
def get_work_order(
    work_order_id: UUID,
    db: Session = Depends(get_db)
):
    work_order = db.query(WorkOrder).filter(
        WorkOrder.id == work_order_id
    ).first()

    if not work_order:
        raise HTTPException(404, "Work order not found")

    return work_order
