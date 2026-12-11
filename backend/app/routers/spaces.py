from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.database import get_db
from app.dependencies import get_current_user
from app.models import BuildingSpace, Building, User
from app.notification_service import notify_roles
from app.schemas.space import SpaceCreate, SpaceResponse

router = APIRouter(prefix="/spaces", tags=["Spaces"])


@router.post("/", response_model=SpaceResponse, status_code=201)
def create_space(
    data: SpaceCreate,
    organization_id: UUID,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if organization_id != user.organization_id:
        raise HTTPException(status_code=403, detail="Cross-organization access is not allowed")
    if user.role not in {"admin", "manager", "engineer"}:
        raise HTTPException(status_code=403, detail="Your role cannot create spaces")
    building = db.query(Building).filter(
        Building.id == data.building_id,
        Building.organization_id == user.organization_id,
    ).first()
    if building is None:
        raise HTTPException(status_code=404, detail="Building not found in this organization")
    if data.parent_space_id is not None:
        parent = db.query(BuildingSpace).filter(
            BuildingSpace.id == data.parent_space_id,
            BuildingSpace.building_id == data.building_id,
        ).first()
        if parent is None:
            raise HTTPException(status_code=404, detail="Parent space not found in this building")
    space = BuildingSpace(**data.model_dump())
    db.add(space)
    notify_roles(
        db, user.organization_id, {"admin", "manager", "engineer"}, exclude_user_id=user.id,
        title_ar="إضافة مساحة جديدة",
        message=f"تمت إضافة مساحة جديدة للمبنى {building.building_code}.",
        notification_type="space_created",
    )
    try:
        db.commit()
        db.refresh(space)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Space code already exists or the building/parent relationship is invalid")
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(status_code=500, detail="Database error while creating space")
    return space


@router.get("/", response_model=list[SpaceResponse])
def get_spaces(
    organization_id: UUID,
    building_id: UUID | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if organization_id != user.organization_id:
        raise HTTPException(status_code=403, detail="Cross-organization access is not allowed")
    query = db.query(BuildingSpace).join(
        Building, BuildingSpace.building_id == Building.id
    ).filter(Building.organization_id == user.organization_id)
    if building_id is not None:
        query = query.filter(BuildingSpace.building_id == building_id)
    return query.order_by(BuildingSpace.created_at.desc()).all()


@router.get("/{space_id}", response_model=SpaceResponse)
def get_space(
    space_id: UUID,
    organization_id: UUID,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if organization_id != user.organization_id:
        raise HTTPException(status_code=403, detail="Cross-organization access is not allowed")
    space = db.query(BuildingSpace).join(
        Building, BuildingSpace.building_id == Building.id
    ).filter(
        BuildingSpace.id == space_id,
        Building.organization_id == user.organization_id,
    ).first()
    if space is None:
        raise HTTPException(status_code=404, detail="Space not found")
    return space
