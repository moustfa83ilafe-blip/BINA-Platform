
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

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


@router.post(
    "/",
    response_model=BuildingResponse,
    status_code=201
)
def create_building(
    building_data: BuildingCreate,
    db: Session = Depends(get_db)
):
    building = Building(**building_data.model_dump())

    db.add(building)

    try:
        db.commit()
        db.refresh(building)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail=(
                "Building code already exists "
                "or organization relationship is invalid"
            )
        )

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Database error while creating building"
        )

    return building


@router.get(
    "/",
    response_model=list[BuildingResponse]
)
def get_buildings(
    organization_id: UUID,
    db: Session = Depends(get_db)
):
    return db.query(Building).filter(
        Building.organization_id == organization_id
    ).order_by(
        Building.created_at.desc()
    ).all()


@router.get(
    "/{building_id}",
    response_model=BuildingResponse
)
def get_building(
    building_id: UUID,
    organization_id: UUID,
    db: Session = Depends(get_db)
):
    building = db.query(Building).filter(
        Building.id == building_id,
        Building.organization_id == organization_id
    ).first()

    if building is None:
        raise HTTPException(
            status_code=404,
            detail="Building not found"
        )

    return building
