from uuid import uuid4

from fastapi.testclient import TestClient

from app.database import SessionLocal
from app.main import app
from app.models import AuditLog, Building, InventoryItem, Organization, User, WorkOrder
from app.security import hash_password

client = TestClient(app)


def test_staff_and_viewer_cannot_issue_work_order_materials():
    suffix = uuid4().hex[:10]
    organization_id = None
    try:
        with SessionLocal() as db:
            organization = Organization(
                code=f"MATROLE-{suffix}",
                name_ar="مؤسسة اختبار صلاحيات المواد",
                organization_type="test",
                is_active=True,
            )
            db.add(organization)
            db.flush()
            staff = User(
                organization_id=organization.id,
                full_name_ar="موظف",
                email=f"staff-{suffix}@example.com",
                password_hash=hash_password("material-role-password"),
                role="staff",
                preferred_language="ar",
                is_active=True,
            )
            viewer = User(
                organization_id=organization.id,
                full_name_ar="مشاهد",
                email=f"viewer-{suffix}@example.com",
                password_hash=hash_password("material-role-password"),
                role="viewer",
                preferred_language="ar",
                is_active=True,
            )
            db.add_all([staff, viewer])
            db.flush()
            building = Building(
                organization_id=organization.id,
                building_code=f"MAT-B-{suffix}",
                name_ar="مبنى الاختبار",
                number_of_floors=1,
            )
            db.add(building)
            db.flush()
            inventory = InventoryItem(
                organization_id=organization.id,
                item_code=f"MAT-I-{suffix}",
                name_ar="مرشح هواء",
                quantity=10,
                minimum_quantity=1,
                unit_cost=75,
            )
            order = WorkOrder(
                organization_id=organization.id,
                building_id=building.id,
                work_order_number=f"MAT-WO-{suffix}",
                title_ar="اختبار صلاحيات صرف المواد",
                work_type="corrective",
                status="pending",
            )
            db.add_all([inventory, order])
            db.commit()
            organization_id = organization.id
            organization_code = organization.code
            inventory_id = inventory.id
            work_order_id = order.id
            staff_email = staff.email
            viewer_email = viewer.email

        for email in (staff_email, viewer_email):
            login = client.post("/api/v1/auth/login", json={
                "organization_code": organization_code,
                "username": email,
                "password": "material-role-password",
            })
            assert login.status_code == 200
            headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
            response = client.post(
                "/api/v1/work-order-materials/",
                headers=headers,
                json={
                    "organization_id": str(organization_id),
                    "work_order_id": str(work_order_id),
                    "inventory_item_id": str(inventory_id),
                    "quantity_used": "2",
                    "unit_cost": "75",
                },
            )
            assert response.status_code == 403

        with SessionLocal() as db:
            saved_inventory = db.query(InventoryItem).filter(
                InventoryItem.id == inventory_id
            ).one()
            assert saved_inventory.quantity == 10
            assert db.query(WorkOrder).filter(
                WorkOrder.id == work_order_id
            ).one().material_cost == 0
            from app.models import WorkOrderMaterial
            assert db.query(WorkOrderMaterial).filter(
                WorkOrderMaterial.work_order_id == work_order_id
            ).count() == 0
    finally:
        if organization_id:
            with SessionLocal() as db:
                db.query(AuditLog).filter(AuditLog.organization_id == organization_id).delete(synchronize_session=False)
                db.query(WorkOrder).filter(WorkOrder.organization_id == organization_id).delete(synchronize_session=False)
                db.query(InventoryItem).filter(InventoryItem.organization_id == organization_id).delete(synchronize_session=False)
                db.query(Building).filter(Building.organization_id == organization_id).delete(synchronize_session=False)
                db.query(User).filter(User.organization_id == organization_id).delete(synchronize_session=False)
                db.query(Organization).filter(Organization.id == organization_id).delete(synchronize_session=False)
                db.commit()
