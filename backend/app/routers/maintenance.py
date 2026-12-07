from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.database import get_db
from app.dependencies import get_current_user
from app.models import MaintenanceRequest, User
from app.notification_service import notify_roles
from app.schemas.maintenance import (
    MaintenanceRequestCreate,
    MaintenanceRequestResponse
)

router = APIRouter(
    prefix="/maintenance",
    tags=["Maintenance Requests"]
)


@router.post(
    "/",
    response_model=MaintenanceRequestResponse,
    status_code=201
)
def create_request(
    data: MaintenanceRequestCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    values = data.model_dump()
    values["organization_id"] = user.organization_id
    values["requester_id"] = user.id
    request = MaintenanceRequest(**values)

    db.add(request)
    notify_roles(
        db, request.organization_id, {"admin", "manager", "engineer"},
        exclude_user_id=request.requester_id,
        title_ar="طلب صيانة جديد",
        message=f"تم تسجيل طلب الصيانة رقم {request.request_number}: {request.title_ar}",
        notification_type="maintenance_created",
    )

    try:
        db.commit()
        db.refresh(request)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail=(
                "Invalid organization, building, asset, "
                "or requester relationship"
            )
        )

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Database error while creating maintenance request"
        )

    return request


@router.get(
    "/",
    response_model=list[MaintenanceRequestResponse]
)
def get_requests(
    building_id: UUID | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    # Tenant identity comes only from the verified token, never a query parameter.
    query = db.query(MaintenanceRequest).filter(
        MaintenanceRequest.organization_id == user.organization_id
    )

    if building_id is not None:
        query = query.filter(
            MaintenanceRequest.building_id == building_id
        )

    return query.order_by(
        MaintenanceRequest.requested_at.desc()
    ).all()


@router.get(
    "/{request_id}",
    response_model=MaintenanceRequestResponse
)
def get_request(
    request_id: UUID,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    request = db.query(MaintenanceRequest).filter(
        MaintenanceRequest.id == request_id,
        MaintenanceRequest.organization_id == user.organization_id
    ).first()

    if request is None:
        raise HTTPException(
            status_code=404,
            detail="Maintenance request not found"
        )

    return request
