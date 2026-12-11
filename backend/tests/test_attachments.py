from uuid import uuid4

from fastapi.testclient import TestClient

from app.database import SessionLocal
from app.main import app
from app.models import Attachment, AuditLog, Building, Notification, Organization, User, WorkOrder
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
                db.query(Notification).filter(Notification.organization_id == organization_id).delete(synchronize_session=False)
                db.query(AuditLog).filter(AuditLog.organization_id == organization_id).delete(synchronize_session=False)
                db.query(Building).filter(Building.organization_id == organization_id).delete(synchronize_session=False)
                db.query(User).filter(User.organization_id == organization_id).delete(synchronize_session=False)
                db.query(Organization).filter(Organization.id == organization_id).delete(synchronize_session=False)
                db.commit()


def test_deleting_parent_record_removes_attachment_content(tmp_path, monkeypatch):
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
        with SessionLocal() as db:
            persisted = db.query(Attachment).filter(Attachment.id == uploaded.json()["id"]).one()
            assert persisted.content == b"%PDF-1.4\\ncleanup test"

        deleted = client.delete(
            f"/api/v1/records/buildings/{building_id}", headers=headers
        )
        assert deleted.status_code == 204
        assert client.get(
            f"/api/v1/attachments/{uploaded.json()['id']}/download", headers=headers
        ).status_code == 404
        with SessionLocal() as db:
            assert db.query(Attachment).filter(
                Attachment.id == uploaded.json()["id"]
            ).first() is None
    finally:
        if organization_id:
            with SessionLocal() as db:
                db.query(Attachment).filter(Attachment.organization_id == organization_id).delete(synchronize_session=False)
                db.query(Notification).filter(Notification.organization_id == organization_id).delete(synchronize_session=False)
                db.query(AuditLog).filter(AuditLog.organization_id == organization_id).delete(synchronize_session=False)
                db.query(Building).filter(Building.organization_id == organization_id).delete(synchronize_session=False)
                db.query(User).filter(User.organization_id == organization_id).delete(synchronize_session=False)
                db.query(Organization).filter(Organization.id == organization_id).delete(synchronize_session=False)
                db.commit()


def test_technician_attachments_are_limited_to_assigned_work_orders_and_own_uploads(tmp_path, monkeypatch):
    from app.routers import attachments

    monkeypatch.setattr(attachments, "UPLOAD_DIR", tmp_path)
    suffix = uuid4().hex[:10]
    organization_id = None
    try:
        with SessionLocal() as db:
            organization = Organization(
                code=f"TECHFILE-{suffix}", name_ar="مؤسسة ملفات الفني",
                organization_type="test", is_active=True,
            )
            db.add(organization)
            db.flush()
            technician = User(
                organization_id=organization.id,
                full_name_ar="فني الملفات",
                email=f"techfile-{suffix}@example.com",
                password_hash=hash_password("technician-file-password"),
                role="technician",
                preferred_language="ar",
                is_active=True,
            )
            engineer = User(
                organization_id=organization.id,
                full_name_ar="مهندس الملفات",
                email=f"engfile-{suffix}@example.com",
                password_hash=hash_password("engineer-file-password"),
                role="engineer",
                preferred_language="ar",
                is_active=True,
            )
            db.add_all([technician, engineer])
            db.flush()
            building = Building(
                organization_id=organization.id,
                building_code=f"TECH-B-{suffix}",
                name_ar="مبنى الفني",
                number_of_floors=1,
            )
            db.add(building)
            db.flush()
            assigned = WorkOrder(
                organization_id=organization.id,
                building_id=building.id,
                work_order_number=f"TECH-ASSIGNED-{suffix}",
                title_ar="أمر مسند للفني",
                work_type="inspection",
                assigned_to=technician.id,
                status="in_progress",
            )
            unassigned = WorkOrder(
                organization_id=organization.id,
                building_id=building.id,
                work_order_number=f"TECH-UNASSIGNED-{suffix}",
                title_ar="أمر غير مسند للفني",
                work_type="inspection",
                status="pending",
            )
            db.add_all([assigned, unassigned])
            db.commit()
            organization_id = organization.id
            assigned_id = assigned.id
            unassigned_id = unassigned.id
            building_id = building.id
            technician_email = technician.email
            engineer_email = engineer.email

        technician_login = client.post("/api/v1/auth/login", json={
            "organization_code": f"TECHFILE-{suffix}",
            "username": technician_email,
            "password": "technician-file-password",
        })
        engineer_login = client.post("/api/v1/auth/login", json={
            "organization_code": f"TECHFILE-{suffix}",
            "username": engineer_email,
            "password": "engineer-file-password",
        })
        assert technician_login.status_code == 200
        assert engineer_login.status_code == 200
        technician_headers = {"Authorization": f"Bearer {technician_login.json()['access_token']}"}
        engineer_headers = {"Authorization": f"Bearer {engineer_login.json()['access_token']}"}
        pdf = b"%PDF-1.4\\nBINA technician attachment test\\n%%EOF"

        building_upload = client.post(
            f"/api/v1/attachments/?entity_type=building&entity_id={building_id}",
            headers=technician_headers,
            files={"file": ("building.pdf", pdf, "application/pdf")},
        )
        assert building_upload.status_code == 404

        unassigned_upload = client.post(
            f"/api/v1/attachments/?entity_type=work_order&entity_id={unassigned_id}",
            headers=technician_headers,
            files={"file": ("unassigned.pdf", pdf, "application/pdf")},
        )
        assert unassigned_upload.status_code == 404

        engineer_building_upload = client.post(
            f"/api/v1/attachments/?entity_type=building&entity_id={building_id}",
            headers=engineer_headers,
            files={"file": ("building-engineer.pdf", pdf, "application/pdf")},
        )
        assert engineer_building_upload.status_code == 201
        building_attachment_id = engineer_building_upload.json()["id"]
        assert client.get(
            f"/api/v1/attachments/?entity_type=building&entity_id={building_id}",
            headers=technician_headers,
        ).status_code == 404
        assert client.get(
            f"/api/v1/attachments/{building_attachment_id}/download",
            headers=technician_headers,
        ).status_code == 404

        engineer_unassigned_upload = client.post(
            f"/api/v1/attachments/?entity_type=work_order&entity_id={unassigned_id}",
            headers=engineer_headers,
            files={"file": ("unassigned-engineer.pdf", pdf, "application/pdf")},
        )
        assert engineer_unassigned_upload.status_code == 201
        unassigned_attachment_id = engineer_unassigned_upload.json()["id"]
        assert client.get(
            f"/api/v1/attachments/?entity_type=work_order&entity_id={unassigned_id}",
            headers=technician_headers,
        ).status_code == 404
        assert client.get(
            f"/api/v1/attachments/{unassigned_attachment_id}/download",
            headers=technician_headers,
        ).status_code == 404

        engineer_upload = client.post(
            f"/api/v1/attachments/?entity_type=work_order&entity_id={assigned_id}",
            headers=engineer_headers,
            files={"file": ("engineer.pdf", pdf, "application/pdf")},
        )
        assert engineer_upload.status_code == 201
        engineer_attachment_id = engineer_upload.json()["id"]
        cannot_delete_engineer_file = client.delete(
            f"/api/v1/attachments/{engineer_attachment_id}",
            headers=technician_headers,
        )
        assert cannot_delete_engineer_file.status_code == 404

        technician_upload = client.post(
            f"/api/v1/attachments/?entity_type=work_order&entity_id={assigned_id}",
            headers=technician_headers,
            files={"file": ("technician.pdf", pdf, "application/pdf")},
        )
        assert technician_upload.status_code == 201
        own_attachment_id = technician_upload.json()["id"]
        assigned_list = client.get(
            f"/api/v1/attachments/?entity_type=work_order&entity_id={assigned_id}",
            headers=technician_headers,
        )
        assert assigned_list.status_code == 200
        assert {item["id"] for item in assigned_list.json()} == {
            engineer_attachment_id, own_attachment_id
        }
        assigned_download = client.get(
            f"/api/v1/attachments/{engineer_attachment_id}/download",
            headers=technician_headers,
        )
        assert assigned_download.status_code == 200
        deleted = client.delete(
            f"/api/v1/attachments/{own_attachment_id}",
            headers=technician_headers,
        )
        assert deleted.status_code == 204
    finally:
        if organization_id:
            with SessionLocal() as db:
                db.query(Attachment).filter(Attachment.organization_id == organization_id).delete(synchronize_session=False)
                db.query(Notification).filter(Notification.organization_id == organization_id).delete(synchronize_session=False)
                db.query(AuditLog).filter(AuditLog.organization_id == organization_id).delete(synchronize_session=False)
                db.query(WorkOrder).filter(WorkOrder.organization_id == organization_id).delete(synchronize_session=False)
                db.query(Building).filter(Building.organization_id == organization_id).delete(synchronize_session=False)
                db.query(User).filter(User.organization_id == organization_id).delete(synchronize_session=False)
                db.query(Organization).filter(Organization.id == organization_id).delete(synchronize_session=False)
                db.commit()
