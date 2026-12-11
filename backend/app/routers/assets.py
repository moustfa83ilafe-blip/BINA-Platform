from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.database import get_db
from app.dependencies import get_current_user
from app.models import Asset, Building, BuildingSpace, User
from app.notification_service import notify_roles
from app.schemas.asset import AssetCreate, AssetResponse

router = APIRouter(prefix="/assets", tags=["Assets"])


@router.post("/", response_model=AssetResponse, status_code=201)
def create_asset(
    data: AssetCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if user.role not in {"admin", "manager", "engineer"}:
        raise HTTPException(status_code=403, detail="Your role cannot create assets")
    values = data.model_dump()
    values["organization_id"] = user.organization_id
    building = None
    if values.get("building_id") is not None:
        building = db.query(Building).filter(
            Building.id == values["building_id"],
            Building.organization_id == user.organization_id,
        ).first()
        if building is None:
            raise HTTPException(status_code=404, detail="Building not found in this organization")
    if values.get("space_id") is not None:
        if building is None:
            raise HTTPException(status_code=422, detail="A building is required when an asset is assigned to a space")
        space = db.query(BuildingSpace).filter(
            BuildingSpace.id == values["space_id"],
            BuildingSpace.building_id == building.id,
        ).first()
        if space is None:
            raise HTTPException(status_code=404, detail="Space not found in this building")
    asset = Asset(**values)
    db.add(asset)
    notify_roles(
        db, user.organization_id, {"admin", "manager", "engineer"}, exclude_user_id=user.id,
        title_ar="تسجيل أصل جديد",
        message=f"تم تسجيل الأصل {asset.asset_code} ضمن أصول المنشأة.",
        notification_type="asset_created",
    )
    try:
        db.commit()
        db.refresh(asset)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Invalid organization, building, or space relationship. Check the asset data.")
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(status_code=500, detail="Database error while creating asset")
    return asset


@router.get("/", response_model=list[AssetResponse])
def get_assets(
    organization_id: UUID,
    building_id: UUID | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if organization_id != user.organization_id:
        raise HTTPException(status_code=403, detail="Cross-organization access is not allowed")
    query = db.query(Asset).filter(Asset.organization_id == user.organization_id)
    if building_id is not None:
        query = query.filter(Asset.building_id == building_id)
    return query.order_by(Asset.created_at.desc()).all()


@router.get("/{asset_id}", response_model=AssetResponse)
def get_asset(
    asset_id: UUID,
    organization_id: UUID,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if organization_id != user.organization_id:
        raise HTTPException(status_code=403, detail="Cross-organization access is not allowed")
    asset = db.query(Asset).filter(
        Asset.id == asset_id,
        Asset.organization_id == user.organization_id,
    ).first()
    if asset is None:
        raise HTTPException(status_code=404, detail="Asset not found")
    return asset
