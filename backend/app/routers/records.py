from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import (
    Asset, Building, BuildingSpace, Contract, InventoryItem,
    MaintenanceRequest, User, WorkOrder, WorkOrderMaterial,
)
from app.schemas.asset import AssetCreate
from app.schemas.building import BuildingCreate
from app.schemas.contract import ContractCreate
from app.schemas.inventory import InventoryItemCreate
from app.schemas.maintenance import MaintenanceRequestCreate
from app.schemas.space import SpaceCreate
from app.schemas.work_order import WorkOrderCreate
from app.schemas.work_order_material import WorkOrderMaterialCreate

router = APIRouter(prefix="/records", tags=["Record Updates and Deletion"])

RESOURCE_MAP = {
    "buildings": (Building, BuildingCreate, {"admin", "manager", "engineer"}),
    "spaces": (BuildingSpace, SpaceCreate, {"admin", "manager", "engineer"}),
    "assets": (Asset, AssetCreate, {"admin", "manager", "engineer"}),
    "maintenance": (MaintenanceRequest, MaintenanceRequestCreate, {"admin", "manager", "engineer", "technician"}),
    "work-orders": (WorkOrder, WorkOrderCreate, {"admin", "manager", "engineer", "technician"}),
    "inventory": (InventoryItem, InventoryItemCreate, {"admin", "manager", "engineer"}),
    "work-order-materials": (WorkOrderMaterial, WorkOrderMaterialCreate, {"admin", "manager", "engineer", "technician"}),
    "contracts": (Contract, ContractCreate, {"admin", "manager"}),
}

def get_owned_record(db: Session, model, record_id: UUID, organization_id: UUID):
    query = db.query(model).filter(model.id == record_id)
    if model is BuildingSpace:
        return query.join(Building, Building.id == BuildingSpace.building_id).filter(
            Building.organization_id == organization_id
        ).first()
    return query.filter(model.organization_id == organization_id).first()

@router.put("/{resource}/{record_id}")
def replace_record(
    resource: str,
    record_id: UUID,
    payload: dict,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    config = RESOURCE_MAP.get(resource)
    if config is None:
        raise HTTPException(status_code=404, detail="Unknown resource")
    model, schema, allowed_roles = config
    if user.role not in allowed_roles:
        raise HTTPException(status_code=403, detail="Your role cannot update this resource")
    record = get_owned_record(db, model, record_id, user.organization_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Record not found")
    try:
        validated = schema.model_validate(payload)
    except ValidationError as exc:
        raise HTTPException(status_code=422, detail=exc.errors(include_url=False, include_context=False, include_input=False))
    values = validated.model_dump()
    supplied_org = values.pop("organization_id", user.organization_id)
    if supplied_org != user.organization_id:
        raise HTTPException(status_code=403, detail="Cross-organization updates are not allowed")
    for key, value in values.items():
        setattr(record, key, value)
    try:
        db.commit()
        db.refresh(record)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Update conflicts with an existing record or relationship")
    return {"id": str(record.id), "resource": resource, "updated": True}

@router.delete("/{resource}/{record_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_record(
    resource: str,
    record_id: UUID,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    config = RESOURCE_MAP.get(resource)
    if config is None:
        raise HTTPException(status_code=404, detail="Unknown resource")
    model, _, allowed_roles = config
    if user.role not in allowed_roles:
        raise HTTPException(status_code=403, detail="Your role cannot delete this resource")
    record = get_owned_record(db, model, record_id, user.organization_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Record not found")
    db.delete(record)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="This record is referenced by other records and cannot be deleted")
    return None
