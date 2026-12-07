from datetime import date, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import Asset, Building, BuildingSpace, Contract, InventoryItem, MaintenanceRequest, User, WorkOrder

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


def _count(db: Session, model, *conditions) -> int:
    return int(db.query(func.count(model.id)).filter(*conditions).scalar() or 0)


@router.get("/summary")
def get_dashboard_summary(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    org_id = user.organization_id
    today = date.today()
    horizon = today + timedelta(days=30)
    return {
        "buildings": _count(db, Building, Building.organization_id == org_id),
        "spaces": _count(db, BuildingSpace, BuildingSpace.building_id.in_(
            db.query(Building.id).filter(Building.organization_id == org_id)
        )),
        "assets": _count(db, Asset, Asset.organization_id == org_id),
        "users": _count(db, User, User.organization_id == org_id, User.is_active.is_(True)),
        "open_maintenance": _count(
            db, MaintenanceRequest,
            MaintenanceRequest.organization_id == org_id,
            MaintenanceRequest.request_status.in_(("open", "pending", "in_progress")),
        ),
        "active_work_orders": _count(
            db, WorkOrder,
            WorkOrder.organization_id == org_id,
            WorkOrder.status.in_(("pending", "in_progress")),
        ),
        "low_stock_items": _count(
            db, InventoryItem,
            InventoryItem.organization_id == org_id,
            InventoryItem.minimum_quantity > 0,
            InventoryItem.quantity <= InventoryItem.minimum_quantity,
        ),
        "contracts_expiring": _count(
            db, Contract,
            Contract.organization_id == org_id,
            Contract.end_date >= today,
            Contract.end_date <= horizon,
            Contract.contract_status != "closed",
        ),
    }
