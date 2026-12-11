from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.notification_service import notify_roles, notify_users
from app.dependencies import get_current_user
from app.models import (
    Asset, Building, BuildingSpace, Contract, InventoryItem,
    Attachment, MaintenanceRequest, User, WorkOrder, WorkOrderMaterial,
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
    if resource == "work-order-materials":
        record = get_owned_record(db, model, record_id, user.organization_id)
        if record is None:
            raise HTTPException(status_code=404, detail="Record not found")
        if user.role == "technician":
            assigned_order = db.query(WorkOrder).filter(
                WorkOrder.id == record.work_order_id,
                WorkOrder.organization_id == user.organization_id,
                WorkOrder.assigned_to == user.id,
            ).first()
            if assigned_order is None:
                raise HTTPException(status_code=403, detail="Material records may be updated only for your assigned work orders")
        supplied_fields = set(payload) - {"organization_id"}
        if not supplied_fields or supplied_fields - {"quantity_used", "unit_cost"}:
            raise HTTPException(status_code=403, detail="Only material quantity and unit cost can be changed")
        try:
            supplied_org = UUID(str(payload.get("organization_id", user.organization_id)))
        except (TypeError, ValueError):
            raise HTTPException(status_code=422, detail="Invalid organization identifier")
        if supplied_org != user.organization_id:
            raise HTTPException(status_code=403, detail="Cross-organization updates are not allowed")
        current_values = {
            field: getattr(record, field)
            for field in schema.model_fields
            if hasattr(record, field)
        }
        current_values.update(payload)
        try:
            validated = schema.model_validate(current_values)
        except ValidationError as exc:
            raise HTTPException(status_code=422, detail=exc.errors(include_url=False, include_context=False, include_input=False))
        inventory = db.query(InventoryItem).filter(
            InventoryItem.id == record.inventory_item_id,
            InventoryItem.organization_id == user.organization_id,
        ).with_for_update().first()
        work_order = db.query(WorkOrder).filter(
            WorkOrder.id == record.work_order_id,
            WorkOrder.organization_id == user.organization_id,
        ).with_for_update().first()
        if inventory is None or work_order is None:
            raise HTTPException(status_code=409, detail="Material inventory or work order relationship is unavailable")
        old_quantity = record.quantity_used
        old_cost = record.unit_cost
        previous_inventory_quantity = inventory.quantity
        new_quantity = validated.quantity_used
        new_cost = validated.unit_cost
        adjusted_stock = inventory.quantity + old_quantity - new_quantity
        if adjusted_stock < 0:
            raise HTTPException(status_code=409, detail="Insufficient inventory quantity")
        inventory.quantity = adjusted_stock
        record.quantity_used = new_quantity
        record.unit_cost = new_cost
        db.flush()
        itemized_total = db.query(func.coalesce(func.sum(
            WorkOrderMaterial.quantity_used * WorkOrderMaterial.unit_cost
        ), 0)).filter(
            WorkOrderMaterial.work_order_id == work_order.id,
            WorkOrderMaterial.organization_id == user.organization_id,
        ).scalar() or 0
        work_order.material_cost = (work_order.additional_material_cost or 0) + itemized_total
        if previous_inventory_quantity > inventory.minimum_quantity and inventory.quantity <= inventory.minimum_quantity:
            notify_roles(
                db, user.organization_id, {"admin", "manager"},
                title_ar="تنبيه انخفاض المخزون",
                message=f"انخفض رصيد الصنف {inventory.item_code} إلى {inventory.quantity}، والحد الأدنى {inventory.minimum_quantity}.",
                notification_type="inventory_low_stock",
            )
        notify_roles(
            db, user.organization_id, {"admin", "manager"}, exclude_user_id=user.id,
            title_ar="تحديث سجل في المنصة",
            message=f"تم تعديل مواد أمر العمل {work_order.work_order_number}.",
            notification_type="record_updated",
        )
        try:
            db.commit()
            db.refresh(record)
        except IntegrityError:
            db.rollback()
            raise HTTPException(status_code=409, detail="Material update conflicts with inventory constraints")
        return {"id": str(record.id), "resource": resource, "updated": True}
    if user.role == "technician":
        technician_fields = {
            "maintenance": {"description", "request_status"},
            "work-orders": {"description", "status", "actual_start", "actual_end"},
        }
        record = get_owned_record(db, model, record_id, user.organization_id)
        if record is None:
            raise HTTPException(status_code=404, detail="Record not found")
        if resource == "work-orders" and record.assigned_to != user.id:
            raise HTTPException(status_code=403, detail="Technicians may update only work orders assigned to them")
        if resource == "maintenance":
            assigned_order = db.query(WorkOrder).filter(
                WorkOrder.request_id == record.id,
                WorkOrder.organization_id == user.organization_id,
                WorkOrder.assigned_to == user.id,
            ).first()
            if assigned_order is None:
                raise HTTPException(status_code=403, detail="Technicians may update only requests linked to their assigned work orders")
        allowed_fields = technician_fields.get(resource, set())
        supplied_fields = set(payload) - {"organization_id"}
        if not supplied_fields or supplied_fields - allowed_fields:
            raise HTTPException(status_code=403, detail="Technicians may update only operational progress fields")
        try:
            supplied_org = UUID(str(payload.get("organization_id", user.organization_id)))
        except (TypeError, ValueError):
            raise HTTPException(status_code=422, detail="Invalid organization identifier")
        if supplied_org != user.organization_id:
            raise HTTPException(status_code=403, detail="Cross-organization updates are not allowed")
        current_values = {
            field: getattr(record, field)
            for field in schema.model_fields
            if hasattr(record, field)
        }
        current_values.update(payload)
        try:
            validated = schema.model_validate(current_values)
        except ValidationError as exc:
            raise HTTPException(status_code=422, detail=exc.errors(include_url=False, include_context=False, include_input=False))
        values = validated.model_dump()
        old_status = getattr(record, "status", None)
        old_request_status = getattr(record, "request_status", None)
        for key in supplied_fields:
            setattr(record, key, values[key])
        if resource == "maintenance" and "request_status" in supplied_fields and record.request_status != old_request_status:
            notify_users(
                db, user.organization_id, [record.requester_id],
                title_ar="تحديث حالة طلب الصيانة",
                message=f"تغيرت حالة طلب الصيانة رقم {record.request_number} إلى: {record.request_status}",
                notification_type="maintenance_status",
            )
            notify_roles(
                db, user.organization_id, {"admin", "manager"},
                exclude_user_ids={record.requester_id, user.id},
                title_ar="تحديث حالة طلب الصيانة",
                message=f"تغيرت حالة طلب الصيانة رقم {record.request_number} إلى: {record.request_status}",
                notification_type="maintenance_status",
            )
        if resource == "work-orders" and "status" in supplied_fields and record.status != old_status:
            requester_ids = []
            if record.request_id is not None:
                source_request = db.query(MaintenanceRequest).filter(
                    MaintenanceRequest.id == record.request_id,
                    MaintenanceRequest.organization_id == user.organization_id,
                ).first()
                if source_request is not None:
                    requester_ids.append(source_request.requester_id)
            notify_users(
                db, user.organization_id, requester_ids,
                title_ar="تحديث حالة أمر العمل",
                message=f"تغيرت حالة أمر العمل رقم {record.work_order_number} إلى: {record.status}",
                notification_type="work_order_status",
            )
            notify_roles(
                db, user.organization_id, {"admin", "manager"},
                exclude_user_ids=set(requester_ids) | {user.id},
                title_ar="تحديث حالة أمر العمل",
                message=f"تغيرت حالة أمر العمل رقم {record.work_order_number} إلى: {record.status}",
                notification_type="work_order_status",
            )
        try:
            db.commit()
            db.refresh(record)
        except IntegrityError:
            db.rollback()
            raise HTTPException(status_code=409, detail="Update conflicts with an existing record or relationship")
        return {"id": str(record.id), "resource": resource, "updated": True}
    record = get_owned_record(db, model, record_id, user.organization_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Record not found")
    previous_status = getattr(record, "status", None)
    previous_assignee = getattr(record, "assigned_to", None)
    previous_inventory_quantity = getattr(record, "quantity", None)
    try:
        validated = schema.model_validate(payload)
    except ValidationError as exc:
        raise HTTPException(status_code=422, detail=exc.errors(include_url=False, include_context=False, include_input=False))
    values = validated.model_dump()
    supplied_org = values.pop("organization_id", user.organization_id)
    if supplied_org != user.organization_id:
        raise HTTPException(status_code=403, detail="Cross-organization updates are not allowed")
    if isinstance(record, BuildingSpace):
        target_building_id = values.get("building_id")
        target_building = db.query(Building).filter(
            Building.id == target_building_id,
            Building.organization_id == user.organization_id,
        ).first()
        if target_building is None:
            raise HTTPException(status_code=404, detail="Building not found in this organization")
        parent_space_id = values.get("parent_space_id")
        if parent_space_id is not None:
            parent_space = db.query(BuildingSpace).join(
                Building, Building.id == BuildingSpace.building_id
            ).filter(
                BuildingSpace.id == parent_space_id,
                BuildingSpace.building_id == target_building_id,
                Building.organization_id == user.organization_id,
            ).first()
            if parent_space is None:
                raise HTTPException(status_code=404, detail="Parent space not found in this building and organization")
    for key, value in values.items():
        setattr(record, key, value)
    if isinstance(record, WorkOrder):
        itemized_total = db.query(func.coalesce(func.sum(
            WorkOrderMaterial.quantity_used * WorkOrderMaterial.unit_cost
        ), 0)).filter(
            WorkOrderMaterial.work_order_id == record.id,
            WorkOrderMaterial.organization_id == user.organization_id,
        ).scalar() or 0
        record.material_cost = (record.additional_material_cost or 0) + itemized_total
        if record.assigned_to is not None and record.assigned_to != previous_assignee:
            notify_users(
                db, user.organization_id, [record.assigned_to],
                title_ar="تم إسناد أمر عمل إليك",
                message=f"تم إسناد أمر العمل رقم {record.work_order_number}: {record.title_ar}",
                notification_type="work_order_assigned",
            )
        if record.status != previous_status:
            recipient_ids = []
            if record.request_id is not None:
                source_request = db.query(MaintenanceRequest).filter(
                    MaintenanceRequest.id == record.request_id,
                    MaintenanceRequest.organization_id == user.organization_id,
                ).first()
                if source_request is not None:
                    recipient_ids.append(source_request.requester_id)
            notify_users(
                db, user.organization_id, recipient_ids,
                title_ar="تحديث حالة أمر العمل",
                message=f"تغيرت حالة أمر العمل رقم {record.work_order_number} إلى: {record.status}",
                notification_type="work_order_status",
            )
            notify_roles(
                db, user.organization_id, {"admin", "manager"},
                exclude_user_ids=set(recipient_ids) | {user.id},
                title_ar="تحديث حالة أمر العمل",
                message=f"تغيرت حالة أمر العمل رقم {record.work_order_number} إلى: {record.status}",
                notification_type="work_order_status",
            )
    if resource == "inventory" and previous_inventory_quantity is not None:
        if previous_inventory_quantity > record.minimum_quantity and record.quantity <= record.minimum_quantity:
            notify_roles(
                db, user.organization_id, {"admin", "manager"},
                title_ar="تنبيه انخفاض المخزون",
                message=f"انخفض رصيد الصنف {record.item_code} إلى {record.quantity}، والحد الأدنى {record.minimum_quantity}.",
                notification_type="inventory_low_stock",
            )
    if resource not in {"maintenance", "work-orders"}:
        notify_roles(
            db, user.organization_id, {"admin", "manager"}, exclude_user_id=user.id,
            title_ar="تحديث سجل في المنصة",
            message=f"تم تحديث سجل {resource} بواسطة {user.full_name_ar}.",
            notification_type="record_updated",
        )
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
    delete_roles = allowed_roles - {"technician"}
    if user.role not in delete_roles:
        raise HTTPException(status_code=403, detail="Your role cannot delete this resource")
    record = get_owned_record(db, model, record_id, user.organization_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Record not found")
    entity_types = {
        "buildings": "building",
        "assets": "asset",
        "maintenance": "maintenance",
        "work-orders": "work_order",
    }
    if resource == "work-order-materials":
        inventory = db.query(InventoryItem).filter(
            InventoryItem.id == record.inventory_item_id,
            InventoryItem.organization_id == user.organization_id,
        ).with_for_update().first()
        work_order = db.query(WorkOrder).filter(
            WorkOrder.id == record.work_order_id,
            WorkOrder.organization_id == user.organization_id,
        ).with_for_update().first()
        if inventory is None or work_order is None:
            raise HTTPException(status_code=409, detail="Material inventory or work order relationship is unavailable")
        inventory.quantity += record.quantity_used
        db.delete(record)
        db.flush()
        itemized_total = db.query(func.coalesce(func.sum(
            WorkOrderMaterial.quantity_used * WorkOrderMaterial.unit_cost
        ), 0)).filter(
            WorkOrderMaterial.work_order_id == work_order.id,
            WorkOrderMaterial.organization_id == user.organization_id,
        ).scalar() or 0
        work_order.material_cost = (work_order.additional_material_cost or 0) + itemized_total
    stored_files = []
    entity_type = entity_types.get(resource)
    if entity_type is not None:
        attachments = db.query(Attachment).filter(
            Attachment.organization_id == user.organization_id,
            Attachment.entity_type == entity_type,
            Attachment.entity_id == record_id,
        ).all()
        from app.routers.attachments import UPLOAD_DIR
        stored_files = [UPLOAD_DIR / item.stored_filename for item in attachments]
        for item in attachments:
            db.delete(item)
    if resource != "work-order-materials":
        db.delete(record)
    notify_roles(
        db, user.organization_id, {"admin", "manager"}, exclude_user_id=user.id,
        title_ar="حذف سجل من المنصة",
        message=f"تم حذف سجل {resource} بواسطة {user.full_name_ar}.",
        notification_type="record_deleted",
    )
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="This record is referenced by other records and cannot be deleted")
    for stored_file in stored_files:
        stored_file.unlink(missing_ok=True)
    return None
