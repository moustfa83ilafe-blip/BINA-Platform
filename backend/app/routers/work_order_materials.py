
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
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


@router.post(
    "/",
    response_model=WorkOrderMaterialResponse,
    status_code=201
)
def create_material(
    data: WorkOrderMaterialCreate,
    db: Session = Depends(get_db)
):
    material = WorkOrderMaterial(**data.model_dump())

    db.add(material)

    try:
        db.commit()
        db.refresh(material)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail=(
                "Invalid organization, work order, "
                "or inventory item relationship"
            )
        )

    return material


@router.get(
    "/",
    response_model=list[WorkOrderMaterialResponse]
)
def get_materials(
    organization_id: UUID,
    work_order_id: UUID | None = None,
    db: Session = Depends(get_db)
):
    query = db.query(WorkOrderMaterial).filter(
        WorkOrderMaterial.organization_id == organization_id
    )

    if work_order_id is not None:
        query = query.filter(
            WorkOrderMaterial.work_order_id == work_order_id
        )

    return query.all()


@router.get(
    "/{material_id}",
    response_model=WorkOrderMaterialResponse
)
def get_material(
    material_id: UUID,
    organization_id: UUID,
    db: Session = Depends(get_db)
):
    material = db.query(WorkOrderMaterial).filter(
        WorkOrderMaterial.id == material_id,
        WorkOrderMaterial.organization_id == organization_id
    ).first()

    if material is None:
        raise HTTPException(
            status_code=404,
            detail="Material not found"
        )

    return material
