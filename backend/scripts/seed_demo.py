"""Create three fictional, fully separated BINA demo tenants and sample workflows.

Runs only when DEMO_SEED_CONFIRM is set to the exact confirmation phrase.
Passwords are supplied through the hosting provider's secret environment variables;
they are never printed or stored in source control.
"""
import os
import sys
from pathlib import Path
from datetime import date, timedelta
from decimal import Decimal

# Make the backend project root importable when this file is run by path.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.database import SessionLocal
from app.models import (
    Asset,
    Building,
    BuildingSpace,
    Contract,
    InventoryItem,
    MaintenanceRequest,
    Organization,
    User,
    WorkOrder,
    WorkOrderMaterial,
)
from app.security import hash_password, verify_password


CONFIRMATION = "CREATE_FICTIONAL_DEMO_DATA"

TENANTS = [
    {
        "code": "NOOR-DEMO",
        "name_ar": "مؤسسة النور لإدارة المرافق",
        "name_en": "Noor Facilities Management",
        "name_fr": "Gestion des installations Noor",
        "admin_email": "admin.noor@example.com",
        "admin_password_env": "DEMO_NOOR_ADMIN_PASSWORD",
        "admin_ar": "مدير مؤسسة النور التجريبية",
        "admin_en": "Noor Demo Administrator",
        "admin_fr": "Administrateur démo Noor",
        "building": ("NOOR-BLD-01", "مبنى النور الرئيسي", "Noor Main Building", "Bâtiment principal Noor"),
        "asset": ("NOOR-AST-01", "وحدة تكييف مركزية", "Central HVAC Unit", "Unité CVC centrale"),
        "item": ("NOOR-INV-01", "مرشح هواء", "Air Filter", "Filtre à air"),
    },
    {
        "code": "OFOQ-DEMO",
        "name_ar": "مؤسسة الأفق للخدمات",
        "name_en": "Ofouq Services",
        "name_fr": "Services Ofouq",
        "admin_email": "admin.ofouq@example.com",
        "admin_password_env": "DEMO_OFOQ_ADMIN_PASSWORD",
        "admin_ar": "مدير مؤسسة الأفق التجريبية",
        "admin_en": "Ofouq Demo Administrator",
        "admin_fr": "Administrateur démo Ofouq",
        "building": ("OFOQ-BLD-01", "مبنى الأفق الإداري", "Ofouq Administration Building", "Bâtiment administratif Ofouq"),
        "asset": ("OFOQ-AST-01", "مصعد المبنى", "Building Elevator", "Ascenseur du bâtiment"),
        "item": ("OFOQ-INV-01", "مصباح LED", "LED Lamp", "Lampe LED"),
    },
    {
        "code": "RIYADA-DEMO",
        "name_ar": "مؤسسة الريادة العقارية",
        "name_en": "Riyada Properties",
        "name_fr": "Immobilier Riyada",
        "admin_email": "admin.riyada@example.com",
        "admin_password_env": "DEMO_RIYADA_ADMIN_PASSWORD",
        "admin_ar": "مدير مؤسسة الريادة التجريبية",
        "admin_en": "Riyada Demo Administrator",
        "admin_fr": "Administrateur démo Riyada",
        "building": ("RIYADA-BLD-01", "مبنى الريادة التجاري", "Riyada Commercial Building", "Bâtiment commercial Riyada"),
        "asset": ("RIYADA-AST-01", "مضخة مياه", "Water Pump", "Pompe à eau"),
        "item": ("RIYADA-INV-01", "صمام مياه", "Water Valve", "Vanne d'eau"),
    },
]


def required_password(env_name: str) -> str:
    value = os.getenv(env_name, "")
    if len(value) < 14:
        raise SystemExit(f"{env_name} must contain at least 14 characters")
    return value


def get_or_create(db, model, filters: dict, values: dict):
    record = db.query(model).filter_by(**filters).first()
    if record is not None:
        return record, False
    record = model(**values)
    db.add(record)
    db.flush()
    return record, True


def seed_tenant(db, item: dict) -> None:
    password = required_password(item["admin_password_env"])
    organization, org_created = get_or_create(
        db,
        Organization,
        {"code": item["code"]},
        {
            "code": item["code"],
            "name_ar": item["name_ar"],
            "name_en": item["name_en"],
            "name_fr": item["name_fr"],
            "organization_type": "facility_owner",
            "subscription_status": "trial",
            "is_active": True,
        },
    )
    admin, user_created = get_or_create(
        db,
        User,
        {"organization_id": organization.id, "email": item["admin_email"]},
        {
            "organization_id": organization.id,
            "full_name_ar": item["admin_ar"],
            "full_name_en": item["admin_en"],
            "full_name_fr": item["admin_fr"],
            "email": item["admin_email"],
            "password_hash": hash_password(password),
            "role": "admin",
            "preferred_language": "ar",
            "is_active": True,
        },
    )
    # These three fixed email addresses are reserved exclusively for the
    # fictional demo tenants. Keep their credentials synchronized with the
    # hosting secrets whenever this explicitly invoked seed script is rerun.
    # Never log the password or its hash.
    password_rotated = False
    if not verify_password(password, admin.password_hash):
        admin.password_hash = hash_password(password)
        password_rotated = not user_created
    admin.role = "admin"
    admin.is_active = True

    building_code, building_ar, building_en, building_fr = item["building"]
    building, _ = get_or_create(
        db,
        Building,
        {"organization_id": organization.id, "building_code": building_code},
        {
            "organization_id": organization.id,
            "building_code": building_code,
            "name_ar": building_ar,
            "name_en": building_en,
            "name_fr": building_fr,
            "building_type": "administrative",
            "address": "Demo address — fictional",
            "city": "Demo City",
            "country": "Libya",
            "total_area": Decimal("2400.00"),
            "number_of_floors": 3,
            "operational_status": "active",
        },
    )

    space, _ = get_or_create(
        db,
        BuildingSpace,
        {"building_id": building.id, "space_code": "FL-01-TECH"},
        {
            "building_id": building.id,
            "space_code": "FL-01-TECH",
            "name_ar": "غرفة الخدمات الفنية",
            "name_en": "Technical Services Room",
            "name_fr": "Local des services techniques",
            "space_type": "technical",
            "floor_number": 1,
            "area": Decimal("45.00"),
        },
    )

    asset_code, asset_ar, asset_en, asset_fr = item["asset"]
    asset, _ = get_or_create(
        db,
        Asset,
        {"organization_id": organization.id, "asset_code": asset_code},
        {
            "organization_id": organization.id,
            "building_id": building.id,
            "space_id": space.id,
            "asset_code": asset_code,
            "name_ar": asset_ar,
            "name_en": asset_en,
            "name_fr": asset_fr,
            "category": "facility_equipment",
            "manufacturer": "Demo Manufacturer",
            "model": "DEMO-100",
            "asset_status": "operational",
            "criticality": "medium",
            "notes": "Fictional demonstration asset.",
        },
    )

    request, _ = get_or_create(
        db,
        MaintenanceRequest,
        {"organization_id": organization.id, "request_number": f"{item['code']}-MR-001"},
        {
            "organization_id": organization.id,
            "building_id": building.id,
            "asset_id": asset.id,
            "requester_id": admin.id,
            "request_number": f"{item['code']}-MR-001",
            "title_ar": "فحص وصيانة دورية",
            "title_en": "Routine inspection and maintenance",
            "title_fr": "Inspection et maintenance périodiques",
            "description": "Fictional demo maintenance request.",
            "priority": "normal",
            "request_status": "open",
        },
    )

    work_order, _ = get_or_create(
        db,
        WorkOrder,
        {"organization_id": organization.id, "work_order_number": f"{item['code']}-WO-001"},
        {
            "organization_id": organization.id,
            "request_id": request.id,
            "building_id": building.id,
            "asset_id": asset.id,
            "assigned_to": admin.id,
            "work_order_number": f"{item['code']}-WO-001",
            "title_ar": "تنفيذ أعمال الصيانة",
            "title_en": "Perform maintenance work",
            "title_fr": "Effectuer les travaux de maintenance",
            "description": "Fictional demo work order.",
            "work_type": "corrective",
            "priority": "normal",
            "status": "pending",
            "labor_cost": Decimal("100.00"),
            "material_cost": Decimal("0.00"),
        },
    )

    item_code, item_ar, item_en, item_fr = item["item"]
    inventory, _ = get_or_create(
        db,
        InventoryItem,
        {"organization_id": organization.id, "item_code": item_code},
        {
            "organization_id": organization.id,
            "item_code": item_code,
            "name_ar": item_ar,
            "name_en": item_en,
            "name_fr": item_fr,
            "category": "maintenance",
            "unit": "piece",
            "quantity": Decimal("20.00"),
            "minimum_quantity": Decimal("5.00"),
            "unit_cost": Decimal("75.00"),
        },
    )

    material_exists = db.query(WorkOrderMaterial.id).filter_by(
        organization_id=organization.id,
        work_order_id=work_order.id,
        inventory_item_id=inventory.id,
    ).first()
    if material_exists is None:
        quantity_used = Decimal("2.00")
        if inventory.quantity < quantity_used:
            raise SystemExit(f"Insufficient demo inventory for {item['code']}")
        inventory.quantity -= quantity_used
        db.add(
            WorkOrderMaterial(
                organization_id=organization.id,
                work_order_id=work_order.id,
                inventory_item_id=inventory.id,
                quantity_used=quantity_used,
                unit_cost=inventory.unit_cost,
            )
        )
        work_order.material_cost = quantity_used * inventory.unit_cost

    today = date.today()
    get_or_create(
        db,
        Contract,
        {"organization_id": organization.id, "contract_number": f"{item['code']}-CT-001"},
        {
            "organization_id": organization.id,
            "contract_number": f"{item['code']}-CT-001",
            "title_ar": "عقد خدمات وصيانة تجريبي",
            "title_en": "Demo maintenance services contract",
            "title_fr": "Contrat démo de services de maintenance",
            "contractor_name": "BINA Demo Services",
            "start_date": today,
            "end_date": today + timedelta(days=365),
            "contract_value": Decimal("25000.00"),
            "contract_status": "active",
        },
    )
    print(
        f"Prepared {item['code']}: organization={'created' if org_created else 'existing'}, "
        f"admin={'created' if user_created else ('password synchronized' if password_rotated else 'existing')}, "
        "demo records ready."
    )


def main() -> None:
    if os.getenv("DEMO_SEED_CONFIRM") != CONFIRMATION:
        raise SystemExit("Set DEMO_SEED_CONFIRM to the documented confirmation phrase to run this demo-only script.")
    # Validate all secrets before creating any records.
    for item in TENANTS:
        required_password(item["admin_password_env"])
    with SessionLocal() as db:
        try:
            for item in TENANTS:
                seed_tenant(db, item)
            db.commit()
        except Exception:
            db.rollback()
            raise
    print("BINA fictional multi-organization demo data is ready. No passwords were printed.")


if __name__ == "__main__":
    main()
