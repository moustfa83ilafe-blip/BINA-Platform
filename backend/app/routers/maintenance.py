
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.database import get_db
from app.models import MaintenanceRequest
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
    db: Session = Depends(get_db)
):
    request = MaintenanceRequest(**data.model_dump())

    db.add(request)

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
    organization_id: UUID,
    building_id: UUID | None = None,
    db: Session = Depends(get_db)
):
    query = db.query(MaintenanceRequest).filter(
        MaintenanceRequest.organization_id == organization_id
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
    organization_id: UUID,
    db: Session = Depends(get_db)
):
    request = db.query(MaintenanceRequest).filter(
        MaintenanceRequest.id == request_id,
        MaintenanceRequest.organization_id == organization_id
    ).first()

    if request is None:
        raise HTTPException(
            status_code=404,
            detail="Maintenance request not found"
        )

    return request
