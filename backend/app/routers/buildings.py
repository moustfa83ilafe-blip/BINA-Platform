
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Building
from app.schemas.building import (
    BuildingCreate,
    BuildingResponse
)

router = APIRouter(
    prefix="/buildings",
    tags=["Buildings"]
)


@router.post("/", response_model=BuildingResponse)
def create_building(
    building_data: BuildingCreate,
    db: Session = Depends(get_db)
):
    building = Building(**building_data.model_dump())

    db.add(building)
    db.commit()
    db.refresh(building)

    return building


@router.get("/", response_model=list[BuildingResponse])
def get_buildings(
    organization_id: UUID = None,
    db: Session = Depends(get_db)
):
    query = db.query(Building)

    if organization_id:
        query = query.filter(
            Building.organization_id == organization_id
        )

    return query.all()


@router.get("/{building_id}", response_model=BuildingResponse)
def get_building(
    building_id: UUID,
    db: Session = Depends(get_db)
):
    building = db.query(Building).filter(
        Building.id == building_id
    ).first()

    if not building:
        raise HTTPException(
            status_code=404,
            detail="Building not found"
        )

    return building
  
