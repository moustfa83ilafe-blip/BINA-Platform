import logging
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.database import get_db
from app.dependencies import get_current_user
from app.models import Building, Asset, MaintenanceRequest, User
from app.notification_service import notify_roles
from app.schemas.maintenance import MaintenanceRequestCreate, MaintenanceRequestResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/maintenance", tags=["Maintenance Requests"])


def _log_integrity_error(stage: str, exc: IntegrityError) -> None:
    """Log database diagnostics only; never log SQL, parameters, or user data."""
    original = exc.orig
    diagnostic = getattr(original, "diag", None)
    constraint_name = getattr(diagnostic, "constraint_name", None)
    sqlstate = (
        getattr(original, "sqlstate", None)
        or getattr(original, "pgcode", None)
    )
    logger.error(
        "Maintenance request integrity error at stage=%s sqlstate=%s constraint=%s",
        stage,
        sqlstate or "unknown",
        constraint_name or "unknown",
    )


@router.post("/", response_model=MaintenanceRequestResponse, status_code=201)
def create_request(
    data: MaintenanceRequestCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    values = data.model_dump()
    values["organization_id"] = user.organization_id
    values["requester_id"] = user.id
    building = db.query(Building).filter(
        Building.id == values["building_id"],
        Building.organization_id == user.organization_id,
    ).first()
    if building is None:
        raise HTTPException(status_code=404, detail="Building not found in this organization")
    if values.get("asset_id") is not None:
        asset = db.query(Asset).filter(
            Asset.id == values["asset_id"],
            Asset.organization_id == user.organization_id,
            Asset.building_id == building.id,
        ).first()
        if asset is None:
            raise HTTPException(status_code=404, detail="Asset not found in this building and organization")
    request = MaintenanceRequest(**values)
    db.add(request)
    stage = "maintenance_request_insert"
    try:
        # Isolate the request insert from notification writes so the failing
        # database constraint can be identified precisely in the service logs.
        db.flush()

        stage = "notification_create"
        notify_roles(
            db, request.organization_id, {"admin", "manager", "engineer"},
            title_ar="طلب صيانة جديد",
            message=f"تم تسجيل طلب الصيانة رقم {request.request_number}: {request.title_ar}",
            notification_type="maintenance_created",
        )
        db.flush()

        stage = "transaction_commit"
        db.commit()
        db.refresh(request)
    except IntegrityError as exc:
        _log_integrity_error(stage, exc)
        db.rollback()
        raise HTTPException(status_code=409, detail="Unable to create maintenance request because of a database integrity conflict")
    except SQLAlchemyError as exc:
        logger.error("Database error while creating maintenance request at stage=%s error_type=%s", stage, type(exc).__name__)
        db.rollback()
        raise HTTPException(status_code=500, detail="Database error while creating maintenance request")
    return request


@router.get("/", response_model=list[MaintenanceRequestResponse])
def get_requests(
    organization_id: UUID,
    building_id: UUID | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if organization_id != user.organization_id:
        raise HTTPException(status_code=403, detail="Cross-organization access is not allowed")
    query = db.query(MaintenanceRequest).filter(
        MaintenanceRequest.organization_id == user.organization_id
    )
    if building_id is not None:
        query = query.filter(MaintenanceRequest.building_id == building_id)
    return query.order_by(MaintenanceRequest.requested_at.desc()).all()


@router.get("/{request_id}", response_model=MaintenanceRequestResponse)
def get_request(
    request_id: UUID,
    organization_id: UUID,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if organization_id != user.organization_id:
        raise HTTPException(status_code=403, detail="Cross-organization access is not allowed")
    request = db.query(MaintenanceRequest).filter(
        MaintenanceRequest.id == request_id,
        MaintenanceRequest.organization_id == user.organization_id,
    ).first()
    if request is None:
        raise HTTPException(status_code=404, detail="Maintenance request not found")
    return request
