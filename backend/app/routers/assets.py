
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Asset, Building, BuildingSpace
from app.schemas.asset import AssetCreate, AssetResponse

router = APIRouter(
    prefix="/assets",
    tags=["Assets"]
)


@router.post("/", response_model=AssetResponse)
def create_asset(
    data: AssetCreate,
    db: Session = Depends(get_db)
):
    building = db.query(Building).filter(
        Building.id == data.building_id
    ).first()

    if not building:
        raise HTTPException(
            status_code=404,
            detail="Building not found"
        )

    if data.space_id:
        space = db.query(BuildingSpace).filter(
            BuildingSpace.id == data.space_id,
            BuildingSpace.building_id == data.building_id
        ).first()

        if not space:
            raise HTTPException(
                status_code=404,
                detail="Space not found in this building"
            )

    asset = Asset(**data.model_dump())

    db.add(asset)
    db.commit()
    db.refresh(asset)

    return asset


@router.get("/", response_model=list[AssetResponse])
def get_assets(
    building_id: UUID = None,
    db: Session = Depends(get_db)
):
    query = db.query(Asset)

    if building_id:
        query = query.filter(
            Asset.building_id == building_id
        )

    return query.all()


@router.get("/{asset_id}", response_model=AssetResponse)
def get_asset(
    asset_id: UUID,
    db: Session = Depends(get_db)
):
    asset = db.query(Asset).filter(
        Asset.id == asset_id
    ).first()

    if not asset:
        raise HTTPException(
            status_code=404,
            detail="Asset not found"
        )

    return asset
