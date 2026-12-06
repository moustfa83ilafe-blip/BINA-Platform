
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.database import get_db
from app.models import Asset
from app.schemas.asset import AssetCreate, AssetResponse

router = APIRouter(
    prefix="/assets",
    tags=["Assets"]
)


@router.post(
    "/",
    response_model=AssetResponse,
    status_code=201
)
def create_asset(
    data: AssetCreate,
    db: Session = Depends(get_db)
):
    asset = Asset(**data.model_dump())

    db.add(asset)

    try:
        db.commit()
        db.refresh(asset)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail=(
                "Invalid organization, building, or space relationship. "
                "Check the asset data."
            )
        )

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Database error while creating asset"
        )

    return asset


@router.get(
    "/",
    response_model=list[AssetResponse]
)
def get_assets(
    organization_id: UUID,
    building_id: UUID | None = None,
    db: Session = Depends(get_db)
):
    query = db.query(Asset).filter(
        Asset.organization_id == organization_id
    )

    if building_id is not None:
        query = query.filter(
            Asset.building_id == building_id
        )

    return query.order_by(
        Asset.created_at.desc()
    ).all()


@router.get(
    "/{asset_id}",
    response_model=AssetResponse
)
def get_asset(
    asset_id: UUID,
    organization_id: UUID,
    db: Session = Depends(get_db)
):
    asset = db.query(Asset).filter(
        Asset.id == asset_id,
        Asset.organization_id == organization_id
    ).first()

    if asset is None:
        raise HTTPException(
            status_code=404,
            detail="Asset not found"
        )

    return asset
