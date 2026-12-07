import csv
import json
from datetime import date, datetime
from decimal import Decimal
from io import StringIO
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import (
    Asset, AuditLog, Building, BuildingSpace, Contract, InventoryItem,
    MaintenanceRequest, User, WorkOrder, WorkOrderMaterial,
)

router = APIRouter(prefix="/reports", tags=["Reports and Export"])
MAX_EXPORT_ROWS = 10000

EXPORTS = {
    "buildings": Building,
    "spaces": BuildingSpace,
    "assets": Asset,
    "maintenance": MaintenanceRequest,
    "work-orders": WorkOrder,
    "inventory": InventoryItem,
    "work-order-materials": WorkOrderMaterial,
    "contracts": Contract,
    "users": User,
    "audit-logs": AuditLog,
}


def _csv_value(value):
    if value is None:
        return ""
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, (dict, list)):
        value = json.dumps(value, ensure_ascii=False, default=str)
    if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@", "\t", "\r")):
        return "'" + value
    return value


@router.get("/export/{resource}")
def export_csv(
    resource: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    model = EXPORTS.get(resource)
    if model is None:
        raise HTTPException(status_code=404, detail="Unknown export resource")
    if resource in {"users", "audit-logs"} and user.role not in {"admin", "manager"}:
        raise HTTPException(status_code=403, detail="Your role cannot export this resource")

    if model is BuildingSpace:
        query = db.query(BuildingSpace).join(
            Building, Building.id == BuildingSpace.building_id
        ).filter(Building.organization_id == user.organization_id)
    elif model is AuditLog:
        query = db.query(AuditLog).filter(AuditLog.organization_id == user.organization_id)
    else:
        query = db.query(model).filter(model.organization_id == user.organization_id)

    rows = query.order_by(model.id).limit(MAX_EXPORT_ROWS + 1).all()
    if len(rows) > MAX_EXPORT_ROWS:
        raise HTTPException(
            status_code=413,
            detail=f"Export is limited to {MAX_EXPORT_ROWS} rows; narrow the report first",
        )

    excluded = {"password_hash"}
    if resource == "audit-logs":
        # Audit payloads can contain sensitive business data; export metadata only.
        excluded.update({"old_values", "new_values"})
    columns = [column.name for column in model.__table__.columns if column.name not in excluded]
    output = StringIO()
    output.write("\ufeff")
    writer = csv.writer(output)
    writer.writerow(columns)
    for row in rows:
        writer.writerow([_csv_value(getattr(row, column)) for column in columns])

    filename = f"bina-{resource}.csv"
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv; charset=utf-8",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "X-Content-Type-Options": "nosniff",
            "X-Export-Row-Count": str(len(rows)),
        },
    )
