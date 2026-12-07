from uuid import uuid4

from fastapi.testclient import TestClient

from app.database import SessionLocal
from app.main import app
from app.models import Building, MaintenanceRequest, Organization, User
from app.security import hash_password

client = TestClient(app)


def test_maintenance_reads_are_scoped_to_authenticated_tenant():
    suffix = uuid4().hex[:10]
    organization_ids = []
    try:
        with SessionLocal() as db:
            first = Organization(
                code=f"MAINT-A-{suffix}",
                name_ar="المؤسسة الأولى",
                organization_type="test",
                is_active=True,
            )
            second = Organization(
                code=f"MAINT-B-{suffix}",
                name_ar="المؤسسة الثانية",
                organization_type="test",
                is_active=True,
            )
            db.add_all([first, second])
            db.flush()

            manager = User(
                organization_id=first.id,
                full_name_ar="مدير المؤسسة الأولى",
                email=f"maintenance-a-{suffix}@example.com",
                password_hash=hash_password("maintenance-tenant-password"),
                role="manager",
                preferred_language="ar",
                is_active=True,
            )
            second_manager = User(
                organization_id=second.id,
                full_name_ar="مدير المؤسسة الثانية",
                email=f"maintenance-b-{suffix}@example.com",
                password_hash=hash_password("maintenance-tenant-password"),
                role="manager",
                preferred_language="ar",
                is_active=True,
            )
            first_building = Building(
                organization_id=first.id,
                building_code=f"MA-{suffix}",
                name_ar="مبنى المؤسسة الأولى",
                number_of_floors=1,
            )
            second_building = Building(
                organization_id=second.id,
                building_code=f"MB-{suffix}",
                name_ar="مبنى المؤسسة الثانية",
                number_of_floors=1,
            )
            db.add_all([manager, second_manager, first_building, second_building])
            db.flush()

            own_request = MaintenanceRequest(
                organization_id=first.id,
                building_id=first_building.id,
                requester_id=manager.id,
                request_number=f"MA-REQ-{suffix}",
                title_ar="طلب المؤسسة الأولى",
                priority="normal",
                request_status="open",
            )
            foreign_request = MaintenanceRequest(
                organization_id=second.id,
                building_id=second_building.id,
                requester_id=second_manager.id,
                request_number=f"MB-REQ-{suffix}",
                title_ar="طلب المؤسسة الثانية",
                priority="normal",
                request_status="open",
            )
            db.add_all([own_request, foreign_request])
            db.commit()

            organization_ids = [first.id, second.id]
            first_code = first.code
            email = manager.email
            own_request_id = own_request.id
            foreign_request_id = foreign_request.id
            second_id = second.id

        login = client.post("/api/v1/auth/login", json={
            "organization_code": first_code,
            "username": email,
            "password": "maintenance-tenant-password",
        })
        assert login.status_code == 200
        headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

        own_list = client.get("/api/v1/maintenance/", headers=headers)
        assert own_list.status_code == 200
        assert [row["id"] for row in own_list.json()] == [str(own_request_id)]

        # Supplying another tenant's organization ID must not widen the query.
        spoofed_list = client.get(
            f"/api/v1/maintenance/?organization_id={second_id}",
            headers=headers,
        )
        assert spoofed_list.status_code == 200
        assert [row["id"] for row in spoofed_list.json()] == [str(own_request_id)]

        own_detail = client.get(
            f"/api/v1/maintenance/{own_request_id}",
            headers=headers,
        )
        assert own_detail.status_code == 200
        assert own_detail.json()["id"] == str(own_request_id)

        foreign_detail = client.get(
            f"/api/v1/maintenance/{foreign_request_id}?organization_id={second_id}",
            headers=headers,
        )
        assert foreign_detail.status_code == 404
    finally:
        if organization_ids:
            with SessionLocal() as db:
                db.query(MaintenanceRequest).filter(
                    MaintenanceRequest.organization_id.in_(organization_ids)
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
