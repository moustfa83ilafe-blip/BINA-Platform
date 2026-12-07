from uuid import uuid4

from fastapi.testclient import TestClient

from app.database import SessionLocal
from app.main import app
from app.models import Attachment, AuditLog, Building, Organization, User
from app.security import hash_password

client = TestClient(app)


def test_private_attachment_upload_list_download_and_reject_invalid_content(tmp_path, monkeypatch):
    from app.routers import attachments

    monkeypatch.setattr(attachments, "UPLOAD_DIR", tmp_path)
    suffix = uuid4().hex[:10]
    organization_id = None
    attachment_id = None
    try:
        with SessionLocal() as db:
            organization = Organization(
                code=f"FILE-{suffix}", name_ar="مؤسسة الملفات",
                organization_type="test", is_active=True,
            )
            db.add(organization)
            db.flush()
            user = User(
                organization_id=organization.id,
                full_name_ar="مهندس الملفات",
                email=f"file-{suffix}@example.com",
                password_hash=hash_password("attachment-test-password"),
                role="engineer",
                preferred_language="ar",
                is_active=True,
            )
            db.add(user)
            db.flush()
            building = Building(
                organization_id=organization.id,
                building_code=f"B-{suffix}",
                name_ar="مبنى تجريبي",
                number_of_floors=1,
            )
            db.add(building)
            db.commit()
            organization_id = organization.id
            building_id = str(building.id)
            email = user.email

        login = client.post("/api/v1/auth/login", json={
            "organization_code": f"FILE-{suffix}",
            "username": email,
            "password": "attachment-test-password",
        })
        assert login.status_code == 200
        headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
        url = f"/api/v1/attachments/?entity_type=building&entity_id={building_id}"
        pdf = b"%PDF-1.4\nBINA attachment test\n%%EOF"

        uploaded = client.post(
            url, headers=headers,
            files={"file": ("inspection.pdf", pdf, "application/pdf")},
        )
        assert uploaded.status_code == 201
        assert uploaded.json()["original_filename"] == "inspection.pdf"
        assert uploaded.json()["file_size"] == len(pdf)
        attachment_id = uploaded.json()["id"]

        listed = client.get(url, headers=headers)
        assert listed.status_code == 200
        assert len(listed.json()) == 1

        downloaded = client.get(
            f"/api/v1/attachments/{attachment_id}/download", headers=headers
        )
        assert downloaded.status_code == 200
        assert downloaded.content == pdf
        assert downloaded.headers["x-content-type-options"] == "nosniff"

        invalid = client.post(
            url, headers=headers,
            files={"file": ("fake.png", b"not a png", "image/png")},
        )
        assert invalid.status_code == 415

        deleted = client.delete(f"/api/v1/attachments/{attachment_id}", headers=headers)
        assert deleted.status_code == 204
        assert client.get(url, headers=headers).json() == []
    finally:
        if organization_id:
            with SessionLocal() as db:
                db.query(Attachment).filter(Attachment.organization_id == organization_id).delete(synchronize_session=False)
                db.query(AuditLog).filter(AuditLog.organization_id == organization_id).delete(synchronize_session=False)
                db.query(Building).filter(Building.organization_id == organization_id).delete(synchronize_session=False)
                db.query(User).filter(User.organization_id == organization_id).delete(synchronize_session=False)
                db.query(Organization).filter(Organization.id == organization_id).delete(synchronize_session=False)
                db.commit()


def test_deleting_parent_record_removes_private_attachment_file(tmp_path, monkeypatch):
    from app.routers import attachments

    monkeypatch.setattr(attachments, "UPLOAD_DIR", tmp_path)
    suffix = uuid4().hex[:10]
    organization_id = None
    building_id = None
    try:
        with SessionLocal() as db:
            organization = Organization(
                code=f"FILEDEL-{suffix}", name_ar="مؤسسة حذف الملفات",
                organization_type="test", is_active=True,
            )
            db.add(organization)
            db.flush()
            user = User(
                organization_id=organization.id,
                full_name_ar="مهندس حذف الملفات",
                email=f"filedel-{suffix}@example.com",
                password_hash=hash_password("attachment-test-password"),
                role="engineer",
                preferred_language="ar",
                is_active=True,
            )
            db.add(user)
            db.flush()
            building = Building(
                organization_id=organization.id,
                building_code=f"BD-{suffix}",
                name_ar="مبنى حذف الملفات",
                number_of_floors=1,
            )
            db.add(building)
            db.commit()
            organization_id = organization.id
            building_id = building.id
            email = user.email

        login = client.post("/api/v1/auth/login", json={
            "organization_code": f"FILEDEL-{suffix}",
            "username": email,
            "password": "attachment-test-password",
        })
        assert login.status_code == 200
        headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
        uploaded = client.post(
            f"/api/v1/attachments/?entity_type=building&entity_id={building_id}",
            headers=headers,
            files={"file": ("delete-me.pdf", b"%PDF-1.4\\ncleanup test", "application/pdf")},
        )
        assert uploaded.status_code == 201
        stored_name = None
        with SessionLocal() as db:
            metadata = db.query(Attachment).filter(
                Attachment.id == uploaded.json()["id"]
            ).one()
            stored_name = metadata.stored_filename
        stored_path = tmp_path / stored_name
        assert stored_path.is_file()

        deleted = client.delete(
            f"/api/v1/records/buildings/{building_id}", headers=headers
        )
        assert deleted.status_code == 204
        assert not stored_path.exists()
        with SessionLocal() as db:
            assert db.query(Attachment).filter(
                Attachment.id == uploaded.json()["id"]
            ).first() is None
    finally:
        if organization_id:
            with SessionLocal() as db:
                db.query(Attachment).filter(Attachment.organization_id == organization_id).delete(synchronize_session=False)
                db.query(AuditLog).filter(AuditLog.organization_id == organization_id).delete(synchronize_session=False)
                db.query(Building).filter(Building.organization_id == organization_id).delete(synchronize_session=False)
                db.query(User).filter(User.organization_id == organization_id).delete(synchronize_session=False)
                db.query(Organization).filter(Organization.id == organization_id).delete(synchronize_session=False)
                db.commit()
