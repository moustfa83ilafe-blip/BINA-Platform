from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.database import get_db
from app.dependencies import get_current_user
from app.models import Building, User
from app.notification_service import notify_roles
from app.schemas.building import BuildingCreate, BuildingResponse

router = APIRouter(prefix="/buildings", tags=["Buildings"])


@router.post("/", response_model=BuildingResponse, status_code=201)
def create_building(
    building_data: BuildingCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if user.role not in {"admin", "manager", "engineer"}:
        raise HTTPException(status_code=403, detail="Your role cannot create buildings")
    values = building_data.model_dump()
    values["organization_id"] = user.organization_id
    building = Building(**values)
    db.add(building)
    notify_roles(
        db, user.organization_id, {"admin", "manager"}, exclude_user_id=user.id,
        title_ar="إضافة مبنى جديد",
        message=f"تمت إضافة المبنى {building.building_code} إلى سجل المنشآت.",
        notification_type="building_created",
    )
    try:
        db.commit()
        db.refresh(building)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Building code already exists or organization relationship is invalid")
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(status_code=500, detail="Database error while creating building")
    return building


@router.get("/", response_model=list[BuildingResponse])
def get_buildings(
    organization_id: UUID,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if organization_id != user.organization_id:
        raise HTTPException(status_code=403, detail="Cross-organization access is not allowed")
    return db.query(Building).filter(
        Building.organization_id == user.organization_id
    ).order_by(Building.created_at.desc()).all()


@router.get("/{building_id}", response_model=BuildingResponse)
def get_building(
    building_id: UUID,
    organization_id: UUID,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if organization_id != user.organization_id:
        raise HTTPException(status_code=403, detail="Cross-organization access is not allowed")
    building = db.query(Building).filter(
        Building.id == building_id,
        Building.organization_id == user.organization_id,
    ).first()
    if building is None:
        raise HTTPException(status_code=404, detail="Building not found")
    return building
