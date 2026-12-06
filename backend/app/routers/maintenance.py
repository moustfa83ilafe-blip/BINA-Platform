
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import MaintenanceRequest, Building, Asset
from app.schemas.maintenance import (
    MaintenanceRequestCreate,
    MaintenanceRequestResponse
)

router = APIRouter(
    prefix="/maintenance",
    tags=["Maintenance Requests"]
)


@router.post("/", response_model=MaintenanceRequestResponse)
def create_request(
    data: MaintenanceRequestCreate,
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

    request = MaintenanceRequest(**data.model_dump())

    db.add(request)
    db.commit()
    db.refresh(request)

    return request


@router.get("/", response_model=list[MaintenanceRequestResponse])
def get_requests(
    building_id: UUID = None,
    db: Session = Depends(get_db)
):
    query = db.query(MaintenanceRequest)

    if building_id:
        query = query.filter(
            MaintenanceRequest.building_id == building_id
        )

    return query.all()


@router.get("/{request_id}", response_model=MaintenanceRequestResponse)
def get_request(
    request_id: UUID,
    db: Session = Depends(get_db)
):
    request = db.query(MaintenanceRequest).filter(
        MaintenanceRequest.id == request_id
    ).first()

    if not request:
        raise HTTPException(404, "Maintenance request not found")

    return request
