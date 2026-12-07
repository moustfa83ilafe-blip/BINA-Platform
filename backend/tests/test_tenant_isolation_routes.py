from decimal import Decimal
from uuid import uuid4

from fastapi.testclient import TestClient

from app.database import SessionLocal
from app.main import app
from app.models import (
    AuditLog, Building, InventoryItem, Organization, User,
    WorkOrder, WorkOrderMaterial,
)
from app.security import hash_password

client = TestClient(app)


def test_legacy_read_routes_remain_scoped_to_authenticated_tenant():
    suffix = uuid4().hex[:10]
    organization_ids = []
    try:
        with SessionLocal() as db:
            first = Organization(
                code=f"TENANT-A-{suffix}", name_ar="المؤسسة الأولى",
                organization_type="test", is_active=True,
            )
            second = Organization(
                code=f"TENANT-B-{suffix}", name_ar="المؤسسة الثانية",
                organization_type="test", is_active=True,
            )
            db.add_all([first, second])
            db.flush()
            manager = User(
                organization_id=first.id,
                full_name_ar="مدير المؤسسة الأولى",
                email=f"tenant-a-{suffix}@example.com",
                password_hash=hash_password("tenant-isolation-password"),
                role="manager",
                preferred_language="ar",
                is_active=True,
            )
            first_building = Building(
                organization_id=first.id,
                building_code=f"A-{suffix}",
                name_ar="مبنى المؤسسة الأولى",
                number_of_floors=1,
            )
            second_building = Building(
                organization_id=second.id,
                building_code=f"B-{suffix}",
                name_ar="مبنى المؤسسة الثانية",
                number_of_floors=1,
            )
            db.add_all([manager, first_building, second_building])
            db.flush()
            first_order = WorkOrder(
                organization_id=first.id,
                building_id=first_building.id,
                work_order_number=f"WO-A-{suffix}",
                title_ar="أمر المؤسسة الأولى",
                work_type="inspection",
                status="pending",
            )
            second_order = WorkOrder(
                organization_id=second.id,
                building_id=second_building.id,
                work_order_number=f"WO-B-{suffix}",
                title_ar="أمر المؤسسة الثانية",
                work_type="inspection",
                status="pending",
            )
            first_item = InventoryItem(
                organization_id=first.id,
                item_code=f"ITEM-A-{suffix}",
                name_ar="مخزون المؤسسة الأولى",
                quantity=Decimal("10"),
                minimum_quantity=Decimal("1"),
                unit_cost=Decimal("2"),
            )
            second_item = InventoryItem(
                organization_id=second.id,
                item_code=f"ITEM-B-{suffix}",
                name_ar="مخزون المؤسسة الثانية",
                quantity=Decimal("10"),
                minimum_quantity=Decimal("1"),
                unit_cost=Decimal("2"),
            )
            db.add_all([first_order, second_order, first_item, second_item])
            db.flush()
            foreign_material = WorkOrderMaterial(
                organization_id=second.id,
                work_order_id=second_order.id,
                inventory_item_id=second_item.id,
                quantity_used=Decimal("1"),
                unit_cost=Decimal("2"),
            )
            db.add(foreign_material)
            db.commit()
            organization_ids = [first.id, second.id]
            second_id = second.id
            second_order_id = second_order.id
            second_item_id = second_item.id
            foreign_material_id = foreign_material.id
            email = manager.email
            first_code = first.code

        login = client.post("/api/v1/auth/login", json={
            "organization_code": first_code,
            "username": email,
            "password": "tenant-isolation-password",
        })
        assert login.status_code == 200
        headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

        organizations = client.get("/api/v1/organizations/", headers=headers)
        assert organizations.status_code == 200
        assert [item["id"] for item in organizations.json()] == [str(organization_ids[0])]

        buildings = client.get(
            f"/api/v1/buildings/?organization_id={second_id}", headers=headers
        )
        assert buildings.status_code == 200
        assert buildings.json() == []

        work_orders = client.get(
            f"/api/v1/work-orders/?organization_id={second_id}", headers=headers
        )
        assert work_orders.status_code == 200
        assert work_orders.json() == []
        foreign_order = client.get(
            f"/api/v1/work-orders/{second_order_id}?organization_id={second_id}",
            headers=headers,
        )
        assert foreign_order.status_code == 404

        materials = client.get(
            f"/api/v1/work-order-materials/?organization_id={second_id}",
            headers=headers,
        )
        assert materials.status_code == 200
        assert materials.json() == []
        foreign_material = client.get(
            f"/api/v1/work-order-materials/{foreign_material_id}?organization_id={second_id}",
            headers=headers,
        )
        assert foreign_material.status_code == 404

        cross_tenant_material = client.post(
            "/api/v1/work-order-materials/",
            headers=headers,
            json={
                "organization_id": str(second_id),
                "work_order_id": str(second_order_id),
                "inventory_item_id": str(second_item_id),
                "quantity_used": "1",
                "unit_cost": "2",
            },
        )
        assert cross_tenant_material.status_code == 404
    finally:
        if organization_ids:
            with SessionLocal() as db:
                db.query(AuditLog).filter(
                    AuditLog.organization_id.in_(organization_ids)
                ).delete(synchronize_session=False)
                db.query(WorkOrderMaterial).filter(
                    WorkOrderMaterial.organization_id.in_(organization_ids)
                ).delete(synchronize_session=False)
                db.query(WorkOrder).filter(
                    WorkOrder.organization_id.in_(organization_ids)
                ).delete(synchronize_session=False)
                db.query(InventoryItem).filter(
                    InventoryItem.organization_id.in_(organization_ids)
                ).delete(synchronize_session=False)
                db.query(Building).filter(
                    Building.organization_id.in_(organization_ids)
                ).delete(synchronize_session=False)
                db.query(User).filter(
                    User.organization_id.in_(organization_ids)
                ).delete(synchronize_session=False)
                db.query(Organization).filter(
                    Organization.id.in_(organization_ids)
                ).delete(synchronize_session=False)
                db.commit()
