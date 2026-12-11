
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.database import get_db
from app.dependencies import get_current_user, require_roles
from app.models import User, WorkOrder
from app.notification_service import notify_roles, notify_users
from app.schemas.work_order import (
    WorkOrderCreate,
    WorkOrderResponse
)

router = APIRouter(
    prefix="/work-orders",
    tags=["Work Orders"]
)


@router.post(
    "/",
    response_model=WorkOrderResponse,
    status_code=201
)
def create_work_order(
    data: WorkOrderCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("admin", "manager", "engineer")),
):
    values = data.model_dump()
    values["organization_id"] = user.organization_id
    values["material_cost"] = values.get("additional_material_cost", 0)
    work_order = WorkOrder(**values)

    db.add(work_order)
    notify_roles(
        db, user.organization_id, {"admin", "manager", "engineer"}, exclude_user_id=user.id,
        title_ar="إنشاء أمر عمل جديد",
        message=f"تم إنشاء أمر العمل رقم {work_order.work_order_number}: {work_order.title_ar}",
        notification_type="work_order_created",
    )
    if work_order.assigned_to is not None:
        notify_users(
            db, work_order.organization_id, [work_order.assigned_to],
            title_ar="أمر عمل جديد مسند إليك",
            message=f"تم إسناد أمر العمل رقم {work_order.work_order_number}: {work_order.title_ar}",
            notification_type="work_order_assigned",
        )

    try:
        db.commit()
        db.refresh(work_order)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail=(
                "Invalid organization, building, request, "
                "asset, or assigned user relationship. "
                "Check the work order data."
            )
        )

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Database error while creating work order"
        )

    return work_order


@router.get(
    "/",
    response_model=list[WorkOrderResponse]
)
def get_work_orders(
    organization_id: UUID,
    building_id: UUID | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if organization_id != user.organization_id:
        raise HTTPException(status_code=403, detail="Cross-organization access is not allowed")
    query = db.query(WorkOrder).filter(
        WorkOrder.organization_id == organization_id
    )

    if building_id is not None:
        query = query.filter(
            WorkOrder.building_id == building_id
        )

    return query.order_by(
        WorkOrder.created_at.desc()
    ).all()


@router.get(
    "/{work_order_id}",
    response_model=WorkOrderResponse
)
def get_work_order(
    work_order_id: UUID,
    organization_id: UUID,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if organization_id != user.organization_id:
        raise HTTPException(status_code=403, detail="Cross-organization access is not allowed")
    work_order = db.query(WorkOrder).filter(
        WorkOrder.id == work_order_id,
        WorkOrder.organization_id == organization_id
    ).first()

    if work_order is None:
        raise HTTPException(
            status_code=404,
            detail="Work order not found"
        )

    return work_order
