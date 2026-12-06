from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from uuid import UUID

from app.database import get_db
from app.models import WorkOrderMaterial
from app.schemas.work_order_material import (
    WorkOrderMaterialCreate,
    WorkOrderMaterialResponse
)

router = APIRouter(
    prefix="/work-order-materials",
    tags=["Work Order Materials"]
)


@router.post("/", response_model=WorkOrderMaterialResponse)
def create_material(
    data: WorkOrderMaterialCreate,
    db: Session = Depends(get_db)
):
    material = WorkOrderMaterial(**data.model_dump())

    db.add(material)

    try:
        db.commit()
        db.refresh(material)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Could not save work order material"
        )

    return material


@router.get("/", response_model=list[WorkOrderMaterialResponse])
def get_materials(
    work_order_id: UUID | None = None,
    db: Session = Depends(get_db)
):
    query = db.query(WorkOrderMaterial)

    if work_order_id:
        query = query.filter(
            WorkOrderMaterial.work_order_id == work_order_id
        )

    return query.all()


@router.get("/{material_id}", response_model=WorkOrderMaterialResponse)
def get_material(
    material_id: UUID,
    db: Session = Depends(get_db)
):
    material = db.query(WorkOrderMaterial).filter(
        WorkOrderMaterial.id == material_id
    ).first()

    if not material:
        raise HTTPException(
            status_code=404,
            detail="Material not found"
        )

    return material
