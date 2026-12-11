from uuid import uuid4

from fastapi.testclient import TestClient

from app.database import SessionLocal
from app.main import app
from app.models import AuditLog, Building, Notification, Organization, User
from app.security import hash_password

client = TestClient(app)


def test_building_creation_notifies_other_active_managers_only():
    suffix = uuid4().hex[:10]
    organization_id = None
    try:
        with SessionLocal() as db:
            organization = Organization(
                code=f"BLD-NOTIF-{suffix}",
                name_ar="اختبار إشعار المبنى",
                organization_type="test",
                is_active=True,
            )
            db.add(organization)
            db.flush()
            admin = User(
                organization_id=organization.id,
                full_name_ar="مدير المنشأة",
                email=f"building-admin-{suffix}@example.com",
                password_hash=hash_password("building-notification-password"),
                role="admin",
                preferred_language="ar",
                is_active=True,
            )
            manager = User(
                organization_id=organization.id,
                full_name_ar="مدير آخر",
                email=f"building-manager-{suffix}@example.com",
                password_hash=hash_password("building-notification-password"),
                role="manager",
                preferred_language="en",
                is_active=True,
            )
            inactive_manager = User(
                organization_id=organization.id,
                full_name_ar="مدير غير نشط",
                email=f"inactive-manager-{suffix}@example.com",
                password_hash=hash_password("building-notification-password"),
                role="manager",
                preferred_language="ar",
                is_active=False,
            )
            db.add_all([admin, manager, inactive_manager])
            db.commit()
            organization_id = organization.id
            org_code = organization.code
            admin_email = admin.email
            manager_id = manager.id

        login = client.post("/api/v1/auth/login", json={
            "organization_code": org_code,
            "username": admin_email,
            "password": "building-notification-password",
        })
        assert login.status_code == 200
        headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
        created = client.post("/api/v1/buildings/", headers=headers, json={
            "organization_id": str(organization_id),
            "building_code": f"BLD-{suffix}",
            "name_ar": "مبنى الاختبار",
            "number_of_floors": 2,
        })
        assert created.status_code == 201

        with SessionLocal() as db:
            notifications = db.query(Notification).filter(
                Notification.organization_id == organization_id,
                Notification.notification_type == "building_created",
            ).all()
            assert len(notifications) == 1
            assert notifications[0].user_id == manager_id
            assert notifications[0].title_en == "New building added"
            assert notifications[0].title_fr == "Nouveau bâtiment ajouté"
            assert notifications[0].is_read is False
    finally:
        if organization_id:
            with SessionLocal() as db:
                db.query(Notification).filter(
                    Notification.organization_id == organization_id
                ).delete(synchronize_session=False)
                db.query(AuditLog).filter(
                    AuditLog.organization_id == organization_id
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
