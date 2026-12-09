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


def test_material_usage_deducts_stock_and_reverses_on_edit_and_delete():
    suffix = uuid4().hex[:10]
    organization_id = None
    work_order_id = None
    inventory_id = None
    material_id = None
    try:
        with SessionLocal() as db:
            organization = Organization(
                code=f"STOCK-{suffix}", name_ar="مؤسسة المخزون",
                organization_type="test", is_active=True,
            )
            db.add(organization)
            db.flush()
            user = User(
                organization_id=organization.id,
                full_name_ar="مهندس المخزون",
                email=f"stock-{suffix}@example.com",
                password_hash=hash_password("stock-test-password"),
                role="engineer",
                preferred_language="ar",
                is_active=True,
            )
            db.add(user)
            db.flush()
            building = Building(
                organization_id=organization.id,
                building_code=f"STOCK-B-{suffix}",
                name_ar="مبنى المخزون",
                number_of_floors=1,
            )
            db.add(building)
            db.flush()
            order = WorkOrder(
                organization_id=organization.id,
                building_id=building.id,
                work_order_number=f"STOCK-WO-{suffix}",
                title_ar="اختبار استهلاك المواد",
                work_type="maintenance",
                status="in_progress",
                additional_material_cost=Decimal("5.00"),
            )
            item = InventoryItem(
                organization_id=organization.id,
                item_code=f"STOCK-I-{suffix}",
                name_ar="قطعة اختبار",
                quantity=Decimal("10"),
                minimum_quantity=Decimal("2"),
                unit_cost=Decimal("3"),
            )
            db.add_all([order, item])
            db.commit()
            organization_id = organization.id
            work_order_id = order.id
            inventory_id = item.id
            building_id = building.id
            email = user.email

        login = client.post("/api/v1/auth/login", json={
            "organization_code": f"STOCK-{suffix}",
            "username": email,
            "password": "stock-test-password",
        })
        assert login.status_code == 200
        headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
        payload = {
            "organization_id": str(organization_id),
            "work_order_id": str(work_order_id),
            "inventory_item_id": str(inventory_id),
            "quantity_used": "4",
            "unit_cost": "2.50",
        }
        created = client.post("/api/v1/work-order-materials/", headers=headers, json=payload)
        assert created.status_code == 201
        material_id = created.json()["id"]

        with SessionLocal() as db:
            item = db.query(InventoryItem).filter(InventoryItem.id == inventory_id).one()
            order = db.query(WorkOrder).filter(WorkOrder.id == work_order_id).one()
            assert item.quantity == Decimal("6.00")
            assert order.material_cost == Decimal("15.00")
            assert order.additional_material_cost == Decimal("0.00")

        insufficient = dict(payload, quantity_used="7")
        rejected = client.post("/api/v1/work-order-materials/", headers=headers, json=insufficient)
        assert rejected.status_code == 409

        updated = client.put(
            f"/api/v1/records/work-order-materials/{material_id}",
            headers=headers,
            json={"quantity_used": "5"},
        )
        assert updated.status_code == 200
        with SessionLocal() as db:
            item = db.query(InventoryItem).filter(InventoryItem.id == inventory_id).one()
            order = db.query(WorkOrder).filter(WorkOrder.id == work_order_id).one()
            assert item.quantity == Decimal("5.00")
            assert order.material_cost == Decimal("17.50")
            assert order.additional_material_cost == Decimal("0.00")

        deleted = client.delete(
            f"/api/v1/records/work-order-materials/{material_id}",
            headers=headers,
        )
        assert deleted.status_code == 204
        with SessionLocal() as db:
            item = db.query(InventoryItem).filter(InventoryItem.id == inventory_id).one()
            order = db.query(WorkOrder).filter(WorkOrder.id == work_order_id).one()
            assert item.quantity == Decimal("10.00")
            assert order.material_cost == Decimal("5.00")
            assert order.additional_material_cost == Decimal("0.00")
            assert db.query(WorkOrderMaterial).filter(
                WorkOrderMaterial.id == material_id
            ).first() is None
    finally:
        if organization_id:
            with SessionLocal() as db:
                db.query(AuditLog).filter(AuditLog.organization_id == organization_id).delete(synchronize_session=False)
                db.query(WorkOrderMaterial).filter(WorkOrderMaterial.organization_id == organization_id).delete(synchronize_session=False)
                db.query(WorkOrder).filter(WorkOrder.organization_id == organization_id).delete(synchronize_session=False)
                db.query(InventoryItem).filter(InventoryItem.organization_id == organization_id).delete(synchronize_session=False)
                db.query(Building).filter(Building.organization_id == organization_id).delete(synchronize_session=False)
                db.query(User).filter(User.organization_id == organization_id).delete(synchronize_session=False)
                db.query(Organization).filter(Organization.id == organization_id).delete(synchronize_session=False)
                db.commit()
