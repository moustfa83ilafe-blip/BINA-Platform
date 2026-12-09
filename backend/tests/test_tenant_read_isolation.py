from uuid import uuid4

from fastapi.testclient import TestClient

from app.database import SessionLocal
from app.main import app
from app.models import AuditLog, Organization, User
from app.security import hash_password

client = TestClient(app)


def test_work_order_and_material_reads_are_limited_to_authenticated_organization():
    suffix = uuid4().hex[:10]
    own_org_id = None
    foreign_org_id = None
    try:
        with SessionLocal() as db:
            own_org = Organization(
                code=f"TENANT-A-{suffix}",
                name_ar="المؤسسة الأولى",
                organization_type="test",
                is_active=True,
            )
            foreign_org = Organization(
                code=f"TENANT-B-{suffix}",
                name_ar="المؤسسة الثانية",
                organization_type="test",
                is_active=True,
            )
            db.add_all([own_org, foreign_org])
            db.flush()
            user = User(
                organization_id=own_org.id,
                full_name_ar="مستخدم اختبار العزل",
                email=f"tenant-{suffix}@example.com",
                password_hash=hash_password("tenant-test-password"),
                role="engineer",
                preferred_language="ar",
                is_active=True,
            )
            db.add(user)
            db.commit()
            own_org_id = own_org.id
            foreign_org_id = foreign_org.id
            email = user.email

        login = client.post("/api/v1/auth/login", json={
            "organization_code": f"TENANT-A-{suffix}",
            "username": email,
            "password": "tenant-test-password",
        })
        assert login.status_code == 200
        headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

        assert client.get(
            f"/api/v1/work-orders/?organization_id={own_org_id}",
            headers=headers,
        ).status_code == 200
        assert client.get(
            f"/api/v1/work-order-materials/?organization_id={own_org_id}",
            headers=headers,
        ).status_code == 200

        foreign_order_list = client.get(
            f"/api/v1/work-orders/?organization_id={foreign_org_id}",
            headers=headers,
        )
        foreign_order_detail = client.get(
            f"/api/v1/work-orders/{uuid4()}?organization_id={foreign_org_id}",
            headers=headers,
        )
        foreign_material_list = client.get(
            f"/api/v1/work-order-materials/?organization_id={foreign_org_id}",
            headers=headers,
        )
        foreign_material_detail = client.get(
            f"/api/v1/work-order-materials/{uuid4()}?organization_id={foreign_org_id}",
            headers=headers,
        )

        assert foreign_order_list.status_code == 403
        assert foreign_order_detail.status_code == 403
        assert foreign_material_list.status_code == 403
        assert foreign_material_detail.status_code == 403
    finally:
        if own_org_id or foreign_org_id:
            with SessionLocal() as db:
                organization_ids = [value for value in (own_org_id, foreign_org_id) if value]
                db.query(AuditLog).filter(
                    AuditLog.organization_id.in_(organization_ids)
                ).delete(synchronize_session=False)
                db.query(User).filter(
                    User.organization_id.in_(organization_ids)
                ).delete(synchronize_session=False)
                db.query(Organization).filter(
                    Organization.id.in_(organization_ids)
                ).delete(synchronize_session=False)
                db.commit()
