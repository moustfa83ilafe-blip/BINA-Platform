from uuid import uuid4

from fastapi.testclient import TestClient

from app.database import SessionLocal
from app.main import app
from app.models import (
    AuditLog, Building, InventoryItem, Notification, Organization,
    User, WorkOrder, WorkOrderMaterial,
)
from app.security import hash_password

client = TestClient(app)


def test_low_stock_notification_is_sent_once_when_threshold_is_crossed():
    suffix = uuid4().hex[:10]
    organization_id = None
    try:
        with SessionLocal() as db:
            organization = Organization(
                code=f"LOWSTOCK-{suffix}",
                name_ar="اختبار تنبيه المخزون",
                organization_type="test",
                is_active=True,
            )
            db.add(organization)
            db.flush()
            admin = User(
                organization_id=organization.id,
                full_name_ar="مدير المخزون",
                email=f"lowstock-{suffix}@example.com",
                password_hash=hash_password("low-stock-test-password"),
                role="admin",
                preferred_language="ar",
                is_active=True,
            )
            building = Building(
                organization_id=organization.id,
                building_code=f"LOW-B-{suffix}",
                name_ar="مبنى اختبار المخزون",
                number_of_floors=1,
            )
            inventory = InventoryItem(
                organization_id=organization.id,
                item_code=f"LOW-I-{suffix}",
                name_ar="مصباح LED",
                quantity=5,
                minimum_quantity=2,
                unit_cost=10,
            )
            db.add_all([admin, building, inventory])
            db.flush()
            order = WorkOrder(
                organization_id=organization.id,
                building_id=building.id,
                work_order_number=f"LOW-WO-{suffix}",
                title_ar="صرف مواد لاختبار التنبيه",
                work_type="inspection",
                status="pending",
            )
            db.add(order)
            db.commit()
            organization_id = organization.id
            organization_code = organization.code
            admin_email = admin.email
            inventory_id = inventory.id
            work_order_id = order.id

        login = client.post("/api/v1/auth/login", json={
            "organization_code": organization_code,
            "username": admin_email,
            "password": "low-stock-test-password",
        })
        assert login.status_code == 200
        headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

        def issue(quantity):
            return client.post(
                "/api/v1/work-order-materials/",
                headers=headers,
                json={
                    "organization_id": str(organization_id),
                    "work_order_id": str(work_order_id),
                    "inventory_item_id": str(inventory_id),
                    "quantity_used": str(quantity),
                    "unit_cost": "10",
                },
            )

        first = issue(3)
        assert first.status_code == 201
        with SessionLocal() as db:
            alerts = db.query(Notification).filter(
                Notification.organization_id == organization_id,
                Notification.notification_type == "inventory_low_stock",
            ).all()
            assert len(alerts) == 1
            assert alerts[0].user_id is not None
            assert alerts[0].is_read is False
            assert alerts[0].title_en == "Low stock alert"
            assert alerts[0].title_fr == "Alerte de stock faible"

        # Further use while already below the threshold must not spam the inbox.
        second = issue(1)
        assert second.status_code == 201
        with SessionLocal() as db:
            alerts = db.query(Notification).filter(
                Notification.organization_id == organization_id,
                Notification.notification_type == "inventory_low_stock",
            ).all()
            assert len(alerts) == 1
            assert db.query(InventoryItem).filter(
                InventoryItem.id == inventory_id
            ).one().quantity == 1

        # Direct inventory edits must also alert when stock crosses the threshold.
        inventory_payload = {
            "organization_id": str(organization_id),
            "item_code": f"LOW-I-{suffix}",
            "name_ar": "مصباح LED",
            "unit": "piece",
            "minimum_quantity": "2",
            "unit_cost": "10",
            "quantity": "5",
        }
        restocked = client.put(
            f"/api/v1/records/inventory/{inventory_id}",
            headers=headers,
            json=inventory_payload,
        )
        assert restocked.status_code == 200
        inventory_payload["quantity"] = "1"
        reduced = client.put(
            f"/api/v1/records/inventory/{inventory_id}",
            headers=headers,
            json=inventory_payload,
        )
        assert reduced.status_code == 200
        with SessionLocal() as db:
            alerts = db.query(Notification).filter(
                Notification.organization_id == organization_id,
                Notification.notification_type == "inventory_low_stock",
            ).all()
            assert len(alerts) == 2
    finally:
        if organization_id:
            with SessionLocal() as db:
                db.query(Notification).filter(
                    Notification.organization_id == organization_id
                ).delete(synchronize_session=False)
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
