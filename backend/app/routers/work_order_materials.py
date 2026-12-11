from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from uuid import UUID

from app.database import get_db
from app.dependencies import get_current_user, require_roles
from app.models import InventoryItem, User, WorkOrder, WorkOrderMaterial
from app.notification_service import notify_roles
from app.schemas.work_order_material import (
    WorkOrderMaterialCreate,
    WorkOrderMaterialResponse
)

router = APIRouter(
    prefix="/work-order-materials",
    tags=["Work Order Materials"]
)


@router.post(
    "/",
    response_model=WorkOrderMaterialResponse,
    status_code=201
)
def create_material(
    data: WorkOrderMaterialCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("admin", "manager", "engineer", "technician")),
):
    values = data.model_dump()
    values["organization_id"] = user.organization_id
    inventory = db.query(InventoryItem).filter(
        InventoryItem.id == values["inventory_item_id"],
        InventoryItem.organization_id == user.organization_id,
    ).with_for_update().first()
    if inventory is None:
        raise HTTPException(status_code=404, detail="Inventory item not found")
    work_order = db.query(WorkOrder).filter(
        WorkOrder.id == values["work_order_id"],
        WorkOrder.organization_id == user.organization_id,
    ).with_for_update().first()
    if work_order is None:
        raise HTTPException(status_code=404, detail="Work order not found")
    if user.role == "technician" and work_order.assigned_to != user.id:
        raise HTTPException(status_code=403, detail="Technicians may record materials only for work orders assigned to them")
    quantity = values["quantity_used"]
    previous_quantity = inventory.quantity
    if inventory.quantity < quantity:
        raise HTTPException(status_code=409, detail="Insufficient inventory quantity")
    inventory.quantity -= quantity
    material = WorkOrderMaterial(**values)
    db.add(material)
    db.flush()
    itemized_total = db.query(func.coalesce(func.sum(
        WorkOrderMaterial.quantity_used * WorkOrderMaterial.unit_cost
    ), 0)).filter(
        WorkOrderMaterial.work_order_id == work_order.id,
        WorkOrderMaterial.organization_id == user.organization_id,
    ).scalar() or 0
    work_order.material_cost = (work_order.additional_material_cost or 0) + itemized_total
    if previous_quantity > inventory.minimum_quantity and inventory.quantity <= inventory.minimum_quantity:
        notify_roles(
            db, user.organization_id, {"admin", "manager"},
            title_ar="تنبيه انخفاض المخزون",
            message=f"انخفض رصيد الصنف {inventory.item_code} إلى {inventory.quantity}، والحد الأدنى {inventory.minimum_quantity}.",
            notification_type="inventory_low_stock",
        )

    try:
        db.commit()
        db.refresh(material)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail=(
                "Invalid organization, work order, "
                "or inventory item relationship"
            )
        )

    return material


@router.get(
    "/",
    response_model=list[WorkOrderMaterialResponse]
)
def get_materials(
    organization_id: UUID,
    work_order_id: UUID | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if organization_id != user.organization_id:
        raise HTTPException(status_code=403, detail="Cross-organization access is not allowed")
    query = db.query(WorkOrderMaterial).filter(
        WorkOrderMaterial.organization_id == organization_id
    )

    if work_order_id is not None:
        query = query.filter(
            WorkOrderMaterial.work_order_id == work_order_id
        )

    return query.all()


@router.get(
    "/{material_id}",
    response_model=WorkOrderMaterialResponse
)
def get_material(
    material_id: UUID,
    organization_id: UUID,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if organization_id != user.organization_id:
        raise HTTPException(status_code=403, detail="Cross-organization access is not allowed")
    material = db.query(WorkOrderMaterial).filter(
        WorkOrderMaterial.id == material_id,
        WorkOrderMaterial.organization_id == organization_id
    ).first()

    if material is None:
        raise HTTPException(
            status_code=404,
            detail="Material not found"
        )

    return material
