from uuid import uuid4

from fastapi.testclient import TestClient

from app.database import SessionLocal
from app.main import app
from app.models import AuditLog, Building, Organization, User
from app.security import hash_password

client = TestClient(app)


def test_csv_export_is_tenant_scoped_and_blocks_formula_injection():
    suffix = uuid4().hex[:10]
    organization_id = None
    try:
        with SessionLocal() as db:
            organization = Organization(
                code=f"CSV-{suffix}", name_ar="مؤسسة التقارير",
                organization_type="test", is_active=True,
            )
            db.add(organization)
            db.flush()
            user = User(
                organization_id=organization.id,
                full_name_ar="موظف التقارير",
                email=f"csv-{suffix}@example.com",
                password_hash=hash_password("csv-test-password"),
                role="staff",
                preferred_language="ar",
                is_active=True,
            )
            db.add(user)
            db.flush()
            building = Building(
                organization_id=organization.id,
                building_code=f"CSV-B-{suffix}",
                name_ar="=SUM(1,1)",
                number_of_floors=1,
            )
            db.add(building)
            db.commit()
            organization_id = organization.id
            email = user.email

        login = client.post("/api/v1/auth/login", json={
            "organization_code": f"CSV-{suffix}",
            "username": email,
            "password": "csv-test-password",
        })
        assert login.status_code == 200
        headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

        exported = client.get("/api/v1/reports/export/buildings", headers=headers)
        assert exported.status_code == 200
        assert "text/csv" in exported.headers["content-type"]
        assert "'=SUM(1,1)" in exported.text
        assert exported.headers["x-export-row-count"] == "1"

        forbidden = client.get("/api/v1/reports/export/users", headers=headers)
        assert forbidden.status_code == 403
    finally:
        if organization_id:
            with SessionLocal() as db:
                db.query(AuditLog).filter(AuditLog.organization_id == organization_id).delete(synchronize_session=False)
                db.query(Building).filter(Building.organization_id == organization_id).delete(synchronize_session=False)
                db.query(User).filter(User.organization_id == organization_id).delete(synchronize_session=False)
                db.query(Organization).filter(Organization.id == organization_id).delete(synchronize_session=False)
                db.commit()


def test_audit_csv_export_omits_change_payloads():
    suffix = uuid4().hex[:10]
    organization_id = None
    try:
        with SessionLocal() as db:
            organization = Organization(
                code=f"AUDIT-{suffix}", name_ar="مؤسسة سجل التدقيق",
                organization_type="test", is_active=True,
            )
            db.add(organization)
            db.flush()
            user = User(
                organization_id=organization.id,
                full_name_ar="مدير التدقيق",
                email=f"audit-{suffix}@example.com",
                password_hash=hash_password("audit-test-password"),
                role="manager",
                preferred_language="ar",
                is_active=True,
            )
            db.add(user)
            db.flush()
            db.add(AuditLog(
                organization_id=organization.id,
                user_id=user.id,
                action="update",
                entity_type="User",
                entity_id=user.id,
                old_values={"email": "old@example.com", "private_value": "DO_NOT_EXPORT"},
                new_values={"email": "new@example.com", "private_value": "DO_NOT_EXPORT"},
            ))
            db.commit()
            organization_id = organization.id
            email = user.email

        login = client.post("/api/v1/auth/login", json={
            "organization_code": f"AUDIT-{suffix}",
            "username": email,
            "password": "audit-test-password",
        })
        assert login.status_code == 200
        headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
        exported = client.get("/api/v1/reports/export/audit-logs", headers=headers)
        assert exported.status_code == 200
        assert "old_values" not in exported.text
        assert "new_values" not in exported.text
        assert "DO_NOT_EXPORT" not in exported.text
        assert "action" in exported.text
    finally:
        if organization_id:
            with SessionLocal() as db:
                db.query(AuditLog).filter(AuditLog.organization_id == organization_id).delete(synchronize_session=False)
                db.query(User).filter(User.organization_id == organization_id).delete(synchronize_session=False)
                db.query(Organization).filter(Organization.id == organization_id).delete(synchronize_session=False)
                db.commit()
