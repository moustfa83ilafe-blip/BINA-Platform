from uuid import uuid4

from fastapi.testclient import TestClient

from app.database import SessionLocal
from app.main import app
from app.models import AuditLog, Building, Notification, Organization, User, WorkOrder
from app.security import hash_password

client = TestClient(app)


def test_technician_can_update_progress_but_cannot_reassign_or_delete_work_order():
    suffix = uuid4().hex[:10]
    organization_id = None
    work_order_id = None
    other_work_order_id = None
    try:
        with SessionLocal() as db:
            organization = Organization(
                code=f"ROLE-{suffix}", name_ar="مؤسسة الصلاحيات",
                organization_type="test", is_active=True,
            )
            db.add(organization)
            db.flush()
            technician = User(
                organization_id=organization.id,
                full_name_ar="فني الاختبار",
                email=f"tech-{suffix}@example.com",
                password_hash=hash_password("role-test-password"),
                role="technician",
                preferred_language="ar",
                is_active=True,
            )
            other_technician = User(
                organization_id=organization.id,
                full_name_ar="فني آخر",
                email=f"other-tech-{suffix}@example.com",
                password_hash=hash_password("role-test-password"),
                role="technician",
                preferred_language="ar",
                is_active=True,
            )
            manager = User(
                organization_id=organization.id,
                full_name_ar="مدير الاختبار",
                email=f"manager-{suffix}@example.com",
                password_hash=hash_password("role-test-password"),
                role="manager",
                preferred_language="ar",
                is_active=True,
            )
            db.add_all([technician, other_technician, manager])
            db.flush()
            building = Building(
                organization_id=organization.id,
                building_code=f"ROLE-B-{suffix}",
                name_ar="مبنى الاختبار",
                number_of_floors=1,
            )
            db.add(building)
            db.flush()
            work_order = WorkOrder(
                organization_id=organization.id,
                building_id=building.id,
                work_order_number=f"ROLE-WO-{suffix}",
                title_ar="فحص صلاحيات أمر العمل",
                work_type="inspection",
                assigned_to=technician.id,
                status="pending",
            )
            db.add(work_order)
            db.flush()
            other_work_order = WorkOrder(
                organization_id=organization.id,
                building_id=building.id,
                work_order_number=f"ROLE-WO-OTHER-{suffix}",
                title_ar="أمر عمل مسند لفني آخر",
                work_type="inspection",
                assigned_to=other_technician.id,
                status="pending",
            )
            db.add(other_work_order)
            db.commit()
            organization_id = organization.id
            work_order_id = work_order.id
            other_work_order_id = other_work_order.id
            technician_id = technician.id
            other_technician_id = other_technician.id
            building_id = building.id
            email = technician.email

        login = client.post("/api/v1/auth/login", json={
            "organization_code": f"ROLE-{suffix}",
            "username": email,
            "password": "role-test-password",
        })
        assert login.status_code == 200
        headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
        creation_attempt = client.post(
            "/api/v1/work-orders/",
            headers=headers,
            json={
                "organization_id": str(organization_id),
                "building_id": str(building_id),
                "work_order_number": f"TECH-CREATE-{suffix}",
                "title_ar": "محاولة فني لإنشاء أمر عمل",
                "work_type": "inspection",
            },
        )
        assert creation_attempt.status_code == 403
        base = f"/api/v1/records/work-orders/{work_order_id}"

        progress = client.put(base, headers=headers, json={"status": "in_progress"})
        assert progress.status_code == 200
        with SessionLocal() as db:
            saved = db.query(WorkOrder).filter(WorkOrder.id == work_order_id).one()
            assert saved.status == "in_progress"

        reassignment = client.put(base, headers=headers, json={"assigned_to": str(other_technician_id)})
        assert reassignment.status_code == 403

        other_order_update = client.put(
            f"/api/v1/records/work-orders/{other_work_order_id}",
            headers=headers, json={"status": "in_progress"},
        )
        assert other_order_update.status_code == 403

        with SessionLocal() as db:
            manager = db.query(User).filter(
                User.organization_id == organization_id, User.role == "manager"
            ).one()
            notices = db.query(Notification).filter(
                Notification.organization_id == organization_id,
                Notification.user_id == manager.id,
                Notification.notification_type == "work_order_status",
            ).all()
            assert len(notices) == 1

        deletion = client.delete(base, headers=headers)
        assert deletion.status_code == 403
    finally:
        if organization_id:
            with SessionLocal() as db:
                db.query(AuditLog).filter(AuditLog.organization_id == organization_id).delete(synchronize_session=False)
                db.query(Notification).filter(Notification.organization_id == organization_id).delete(synchronize_session=False)
                if work_order_id:
                    db.query(WorkOrder).filter(WorkOrder.id.in_([work_order_id, other_work_order_id])).delete(synchronize_session=False)
                db.query(Building).filter(Building.organization_id == organization_id).delete(synchronize_session=False)
                db.query(User).filter(User.organization_id == organization_id).delete(synchronize_session=False)
                db.query(Organization).filter(Organization.id == organization_id).delete(synchronize_session=False)
                db.commit()
