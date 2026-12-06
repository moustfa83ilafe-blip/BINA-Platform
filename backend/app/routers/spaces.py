
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import BuildingSpace, Building
from app.schemas.space import SpaceCreate, SpaceResponse

router = APIRouter(
    prefix="/spaces",
    tags=["Spaces"]
)


@router.post("/", response_model=SpaceResponse)
def create_space(
    data: SpaceCreate,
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

    if data.parent_space_id:
        parent = db.query(BuildingSpace).filter(
            BuildingSpace.id == data.parent_space_id,
            BuildingSpace.building_id == data.building_id
        ).first()

        if not parent:
            raise HTTPException(
                status_code=404,
                detail="Parent space not found in this building"
            )

    space = BuildingSpace(**data.model_dump())

    db.add(space)
    db.commit()
    db.refresh(space)

    return space


@router.get("/", response_model=list[SpaceResponse])
def get_spaces(
    building_id: UUID = None,
    db: Session = Depends(get_db)
):
    query = db.query(BuildingSpace)

    if building_id:
        query = query.filter(
            BuildingSpace.building_id == building_id
        )

    return query.all()


@router.get("/{space_id}", response_model=SpaceResponse)
def get_space(
    space_id: UUID,
    db: Session = Depends(get_db)
):
    space = db.query(BuildingSpace).filter(
        BuildingSpace.id == space_id
    ).first()

    if not space:
        raise HTTPException(
            status_code=404,
            detail="Space not found"
        )

    return space
