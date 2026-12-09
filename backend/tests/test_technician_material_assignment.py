from decimal import Decimal
from uuid import uuid4

from fastapi.testclient import TestClient

from app.database import SessionLocal
from app.main import app
from app.models import (
    AuditLog,
    Building,
    InventoryItem,
    Organization,
    User,
    WorkOrder,
    WorkOrderMaterial,
)
from app.security import hash_password

client = TestClient(app)


def test_technician_can_issue_materials_only_for_assigned_work_orders():
    suffix = uuid4().hex[:10]
    organization_id = None
    try:
        with SessionLocal() as db:
            organization = Organization(
                code=f"TECHMAT-{suffix}",
                name_ar="مؤسسة اختبار الفنيين",
                organization_type="test",
                is_active=True,
            )
            db.add(organization)
            db.flush()

            assigned_technician = User(
                organization_id=organization.id,
                full_name_ar="الفني المكلّف",
                email=f"assigned-{suffix}@example.com",
                password_hash=hash_password("technician-material-password"),
                role="technician",
                preferred_language="ar",
                is_active=True,
            )
            other_technician = User(
                organization_id=organization.id,
                full_name_ar="الفني غير المكلّف",
                email=f"other-{suffix}@example.com",
                password_hash=hash_password("technician-material-password"),
                role="technician",
                preferred_language="ar",
                is_active=True,
            )
            building = Building(
                organization_id=organization.id,
                building_code=f"TECHMAT-B-{suffix}",
                name_ar="مبنى اختبار الفنيين",
                number_of_floors=1,
            )
            db.add_all([assigned_technician, other_technician, building])
            db.flush()

            inventory = InventoryItem(
                organization_id=organization.id,
                item_code=f"TECHMAT-I-{suffix}",
                name_ar="مرشح هواء",
                quantity=Decimal("10.00"),
                minimum_quantity=Decimal("1.00"),
                unit_cost=Decimal("75.00"),
            )
            order = WorkOrder(
                organization_id=organization.id,
                building_id=building.id,
                assigned_to=assigned_technician.id,
                work_order_number=f"TECHMAT-WO-{suffix}",
                title_ar="اختبار صلاحية الفني",
                work_type="inspection",
                status="pending",
            )
            db.add_all([inventory, order])
            db.commit()

            organization_id = organization.id
            organization_code = organization.code
            inventory_id = inventory.id
            work_order_id = order.id
            assigned_email = assigned_technician.email
            other_email = other_technician.email

        payload = {
            "organization_id": str(organization_id),
            "work_order_id": str(work_order_id),
            "inventory_item_id": str(inventory_id),
            "quantity_used": "2",
            "unit_cost": "75",
        }

        other_login = client.post("/api/v1/auth/login", json={
            "organization_code": organization_code,
            "username": other_email,
            "password": "technician-material-password",
        })
        assert other_login.status_code == 200
        other_headers = {
            "Authorization": f"Bearer {other_login.json()['access_token']}"
        }
        forbidden = client.post(
            "/api/v1/work-order-materials/",
            headers=other_headers,
            json=payload,
        )
        assert forbidden.status_code == 403

        with SessionLocal() as db:
            assert db.query(InventoryItem).filter(
                InventoryItem.id == inventory_id
            ).one().quantity == Decimal("10.00")
            assert db.query(WorkOrderMaterial).filter(
                WorkOrderMaterial.work_order_id == work_order_id
            ).count() == 0

        assigned_login = client.post("/api/v1/auth/login", json={
            "organization_code": organization_code,
            "username": assigned_email,
            "password": "technician-material-password",
        })
        assert assigned_login.status_code == 200
        assigned_headers = {
            "Authorization": f"Bearer {assigned_login.json()['access_token']}"
        }
        created = client.post(
            "/api/v1/work-order-materials/",
            headers=assigned_headers,
            json=payload,
        )
        assert created.status_code == 201

        with SessionLocal() as db:
            assert db.query(InventoryItem).filter(
                InventoryItem.id == inventory_id
            ).one().quantity == Decimal("8.00")
            assert db.query(WorkOrder).filter(
                WorkOrder.id == work_order_id
            ).one().material_cost == Decimal("150.00")
            assert db.query(WorkOrderMaterial).filter(
                WorkOrderMaterial.work_order_id == work_order_id
            ).count() == 1
    finally:
        if organization_id:
            with SessionLocal() as db:
                db.query(AuditLog).filter(
                    AuditLog.organization_id == organization_id
                ).delete(synchronize_session=False)
                db.query(WorkOrderMaterial).filter(
                    WorkOrderMaterial.organization_id == organization_id
                ).delete(synchronize_session=False)
                db.query(WorkOrder).filter(
                    WorkOrder.organization_id == organization_id
                ).delete(synchronize_session=False)
                db.query(InventoryItem).filter(
                    InventoryItem.organization_id == organization_id
                ).delete(synchronize_session=False)
                db.query(Building).filter(
                    Building.organization_id == organization_id
                ).delete(synchronize_session=False)
                db.query(User).filter(
                    User.organization_id == organization_id
                ).delete(synchronize_session=False)
                db.query(Organization).filter(
                    Organization.id == organization_id
                ).delete(synchronize_session=False)
                db.commit()
