import hashlib
from uuid import uuid4

from fastapi.testclient import TestClient

from app.database import SessionLocal
from app.main import app
from app.models import Attachment, AuditLog, Building, Organization, User
from app.security import hash_password

client = TestClient(app)


def test_attachment_endpoints_reject_foreign_organization_records(tmp_path, monkeypatch):
    from app.routers import attachments

    monkeypatch.setattr(attachments, "UPLOAD_DIR", tmp_path)
    suffix = uuid4().hex[:10]
    organization_ids = []
    try:
        with SessionLocal() as db:
            own_org = Organization(
                code=f"ATT-OWN-{suffix}",
                name_ar="مؤسسة المرفقات الأولى",
                organization_type="test",
                is_active=True,
            )
            foreign_org = Organization(
                code=f"ATT-FOREIGN-{suffix}",
                name_ar="مؤسسة المرفقات الثانية",
                organization_type="test",
                is_active=True,
            )
            db.add_all([own_org, foreign_org])
            db.flush()

            own_user = User(
                organization_id=own_org.id,
                full_name_ar="مستخدم المؤسسة الأولى",
                email=f"att-own-{suffix}@example.com",
                password_hash=hash_password("attachment-tenant-test-password"),
                role="engineer",
                preferred_language="ar",
                is_active=True,
            )
            foreign_user = User(
                organization_id=foreign_org.id,
                full_name_ar="مستخدم المؤسسة الثانية",
                email=f"att-foreign-{suffix}@example.com",
                password_hash=hash_password("attachment-tenant-test-password"),
                role="engineer",
                preferred_language="ar",
                is_active=True,
            )
            db.add_all([own_user, foreign_user])
            db.flush()

            foreign_building = Building(
                organization_id=foreign_org.id,
                building_code=f"ATT-B-{suffix}",
                name_ar="مبنى المؤسسة الثانية",
                number_of_floors=1,
            )
            db.add(foreign_building)
            db.flush()

            pdf = b"%PDF-1.4\\nBINA cross-tenant attachment test\\n%%EOF"
            stored_name = f"{uuid4().hex}.pdf"
            (tmp_path / stored_name).write_bytes(pdf)
            foreign_attachment = Attachment(
                organization_id=foreign_org.id,
                uploaded_by=foreign_user.id,
                entity_type="building",
                entity_id=foreign_building.id,
                original_filename="foreign.pdf",
                stored_filename=stored_name,
                content_type="application/pdf",
                file_size=len(pdf),
                sha256=hashlib.sha256(pdf).hexdigest(),
            )
            db.add(foreign_attachment)
            db.commit()

            organization_ids = [own_org.id, foreign_org.id]
            own_org_code = own_org.code
            own_email = own_user.email
            foreign_building_id = foreign_building.id
            foreign_attachment_id = foreign_attachment.id

        login = client.post(
            "/api/v1/auth/login",
            json={
                "organization_code": own_org_code,
                "username": own_email,
                "password": "attachment-tenant-test-password",
            },
        )
        assert login.status_code == 200
        headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

        foreign_list = client.get(
            f"/api/v1/attachments/?entity_type=building&entity_id={foreign_building_id}",
            headers=headers,
        )
        assert foreign_list.status_code == 404

        foreign_download = client.get(
            f"/api/v1/attachments/{foreign_attachment_id}/download",
            headers=headers,
        )
        assert foreign_download.status_code == 404

        foreign_upload = client.post(
            f"/api/v1/attachments/?entity_type=building&entity_id={foreign_building_id}",
            headers=headers,
            files={"file": ("attempt.pdf", b"%PDF-1.4\\nforbidden\\n%%EOF", "application/pdf")},
        )
        assert foreign_upload.status_code == 404
    finally:
        if organization_ids:
            with SessionLocal() as db:
                db.query(Attachment).filter(
                    Attachment.organization_id.in_(organization_ids)
                ).delete(synchronize_session=False)
                db.query(AuditLog).filter(
                    AuditLog.organization_id.in_(organization_ids)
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
