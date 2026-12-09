from fastapi.testclient import TestClient
from app.main import app
from sqlalchemy import inspect
from app.database import engine, SessionLocal, AuthorizationError
import pytest
from app.models import AuditLog, Building, Organization, User
from app.security import hash_password
import uuid
client = TestClient(app)

def test_health_is_public():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_business_routes_require_authentication():
    response = client.get("/api/v1/organizations/")
    assert response.status_code == 401

def test_readiness_checks_database_connection():
    response = client.get("/api/v1/health/ready")
    assert response.status_code == 200
    assert response.json()["database"] == "connected"

def test_user_and_contract_routes_are_registered():
    schema = client.get("/openapi.json").json()
    assert "/api/v1/users/" in schema["paths"]
    assert "/api/v1/contracts/" in schema["paths"]
    assert "/api/v1/dashboard/summary" in schema["paths"]
    assert "/api/v1/records/{resource}/{record_id}" in schema["paths"]

def test_initial_migration_created_core_tables():
    inspector = inspect(engine)
    tables = set(inspector.get_table_names(schema="bina"))
    assert {"organizations", "users", "buildings", "building_spaces", "assets", "maintenance_requests", "work_orders", "inventory_items", "work_order_materials", "contracts", "notifications", "audit_logs"}.issubset(tables)
    building_indexes = {item["name"] for item in inspector.get_indexes("building_spaces", schema="bina")}
    audit_indexes = {item["name"] for item in inspector.get_indexes("audit_logs", schema="bina")}
    assert "idx_building_spaces_building" in building_indexes
    assert "idx_audit_logs_org_date" in audit_indexes

def test_user_management_and_record_mutations_require_authentication():
    assert client.get("/api/v1/users/").status_code == 401
    assert client.get("/api/v1/audit-logs/").status_code == 401
    assert client.get("/api/v1/dashboard/summary").status_code == 401
    assert client.put("/api/v1/records/buildings/00000000-0000-0000-0000-000000000001", json={}).status_code == 401

def test_tenant_mutations_create_audit_entries():
    suffix = uuid.uuid4().hex[:10]
    with SessionLocal() as db:
        organization = Organization(code=f"TEST-{suffix}", name_ar="اختبار", organization_type="test")
        db.add(organization)
        db.commit()
        admin = User(
            organization_id=organization.id,
            full_name_ar="مدير اختبار",
            email=f"{suffix}@example.test",
            password_hash=hash_password("test-password-long-enough"),
            role="admin",
            preferred_language="ar",
            is_active=True,
        )
        db.add(admin)
        db.commit()
        db.info.update(organization_id=organization.id, user_id=admin.id, user_role="admin")
        building = Building(
            organization_id=organization.id,
            building_code=f"B-{suffix}",
            name_ar="مبنى تجريبي",
            number_of_floors=1,
        )
        db.add(building)
        db.commit()
        entry = db.query(AuditLog).filter(
            AuditLog.entity_type == "Building",
            AuditLog.entity_id == building.id,
            AuditLog.action == "create",
        ).first()
        assert entry is not None
        assert entry.user_id == admin.id
        db.info.clear()
        db.query(AuditLog).filter(AuditLog.organization_id == organization.id).delete(synchronize_session=False)
        db.query(Building).filter(Building.id == building.id).delete(synchronize_session=False)
        db.query(User).filter(User.id == admin.id).delete(synchronize_session=False)
        db.query(Organization).filter(Organization.id == organization.id).delete(synchronize_session=False)
        db.commit()

def test_tenant_scope_hides_other_organizations_and_blocks_cross_tenant_writes():
    suffix = uuid.uuid4().hex[:10]
    with SessionLocal() as db:
        first = Organization(code=f"A-{suffix}", name_ar="المؤسسة الأولى", organization_type="test")
        second = Organization(code=f"B-{suffix}", name_ar="المؤسسة الثانية", organization_type="test")
        db.add_all([first, second])
        db.commit()
        own = Building(organization_id=first.id, building_code=f"OWN-{suffix}", name_ar="مبنى المؤسسة الأولى", number_of_floors=1)
        foreign = Building(organization_id=second.id, building_code=f"OTHER-{suffix}", name_ar="مبنى المؤسسة الثانية", number_of_floors=1)
        db.add_all([own, foreign])
        db.commit()

        db.info.update(organization_id=first.id, user_role="engineer")
        visible = db.query(Building).all()
        assert [item.id for item in visible] == [own.id]

        db.add(Building(organization_id=second.id, building_code=f"BAD-{suffix}", name_ar="كتابة غير مسموحة", number_of_floors=1))
        with pytest.raises(AuthorizationError):
            db.commit()
        db.rollback()
        db.info.clear()

        db.query(Building).filter(Building.organization_id.in_([first.id, second.id])).delete(synchronize_session=False)
        db.query(Organization).filter(Organization.id.in_([first.id, second.id])).delete(synchronize_session=False)
        db.commit()

def test_dashboard_returns_authenticated_organization_metrics():
    suffix = uuid.uuid4().hex[:10]
    email = f"admin-{suffix}@example.com"
    organization = None
    with SessionLocal() as db:
        organization = Organization(
            code=f"DASH-{suffix}", name_ar="مؤسسة لوحة التحكم",
            organization_type="test", is_active=True,
        )
        db.add(organization)
        db.flush()
        admin = User(
            organization_id=organization.id,
            full_name_ar="مدير لوحة التحكم",
            email=email,
            password_hash=hash_password("dashboard-test-password"),
            role="admin",
            preferred_language="ar",
            is_active=True,
        )
        db.add(admin)
        db.add(Building(
            organization_id=organization.id,
            building_code=f"D-{suffix}",
            name_ar="مبنى لوحة التحكم",
            number_of_floors=1,
        ))
        db.commit()
        organization_id = organization.id

    try:
        login_response = client.post("/api/v1/auth/login", json={
            "organization_code": f"DASH-{suffix}",
            "username": email,
            "password": "dashboard-test-password",
        })
        assert login_response.status_code == 200
        token = login_response.json()["access_token"]
        response = client.get(
            "/api/v1/dashboard/summary",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert response.status_code == 200
        assert response.json()["buildings"] == 1
        assert response.json()["users"] == 1
    finally:
        with SessionLocal() as db:
            db.query(AuditLog).filter(AuditLog.organization_id == organization_id).delete(synchronize_session=False)
            db.query(Building).filter(Building.organization_id == organization_id).delete(synchronize_session=False)
            db.query(User).filter(User.organization_id == organization_id).delete(synchronize_session=False)
            db.query(Organization).filter(Organization.id == organization_id).delete(synchronize_session=False)
            db.commit()

def test_updated_at_trigger_refreshes_building_timestamp():
    suffix = uuid.uuid4().hex[:10]
    with SessionLocal() as db:
        organization = Organization(code=f"TIME-{suffix}", name_ar="اختبار الوقت", organization_type="test")
        db.add(organization)
        db.flush()
        building = Building(
            organization_id=organization.id,
            building_code=f"T-{suffix}",
            name_ar="الاسم الأول",
            number_of_floors=1,
        )
        db.add(building)
        db.commit()
        original_updated_at = building.updated_at
        building.name_ar = "الاسم المعدل"
        db.commit()
        db.refresh(building)
        assert building.updated_at > original_updated_at
        db.query(AuditLog).filter(AuditLog.organization_id == organization.id).delete(synchronize_session=False)
        db.query(Building).filter(Building.id == building.id).delete(synchronize_session=False)
        db.query(Organization).filter(Organization.id == organization.id).delete(synchronize_session=False)
        db.commit()


def test_render_postgres_urls_use_psycopg3_driver():
    from app.database import normalize_database_url

    assert normalize_database_url("postgres://demo:secret@host:5432/bina") == "postgresql+psycopg://demo:secret@host:5432/bina"
    assert normalize_database_url("postgresql://demo:secret@host:5432/bina") == "postgresql+psycopg://demo:secret@host:5432/bina"
    assert normalize_database_url("sqlite:///demo.db") == "sqlite:///demo.db"


def test_api_tenant_scope_rejects_foreign_organization_filter_and_blocks_foreign_create():
    suffix = uuid.uuid4().hex[:10]
    first = second = user = own = foreign = None
    first_id = second_id = foreign_building_id = None
    try:
        with SessionLocal() as db:
            first = Organization(code=f"API-A-{suffix}", name_ar="المؤسسة الأولى", organization_type="test")
            second = Organization(code=f"API-B-{suffix}", name_ar="المؤسسة الثانية", organization_type="test")
            db.add_all([first, second])
            db.flush()
            user = User(
                organization_id=first.id,
                full_name_ar="مهندس اختبار العزل",
                email=f"tenant-api-{suffix}@example.com",
                password_hash=hash_password("tenant-api-test-password"),
                role="engineer",
                preferred_language="ar",
                is_active=True,
            )
            db.add(user)
            db.flush()
            own = Building(
                organization_id=first.id,
                building_code=f"API-OWN-{suffix}",
                name_ar="مبنى المؤسسة الأولى",
                number_of_floors=1,
            )
            foreign = Building(
                organization_id=second.id,
                building_code=f"API-FOREIGN-{suffix}",
                name_ar="مبنى المؤسسة الثانية",
                number_of_floors=1,
            )
            db.add_all([own, foreign])
            db.commit()
            first_id, second_id = first.id, second.id
            foreign_building_id = foreign.id

        login = client.post("/api/v1/auth/login", json={
            "organization_code": f"API-A-{suffix}",
            "username": f"tenant-api-{suffix}@example.com",
            "password": "tenant-api-test-password",
        })
        assert login.status_code == 200
        headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

        own_response = client.get(
            "/api/v1/buildings/",
            params={"organization_id": str(first_id)},
            headers=headers,
        )
        assert own_response.status_code == 200
        assert [item["building_code"] for item in own_response.json()] == [f"API-OWN-{suffix}"]

        foreign_response = client.get(
            "/api/v1/buildings/",
            params={"organization_id": str(second_id)},
            headers=headers,
        )
        assert foreign_response.status_code == 403

        foreign_detail = client.get(
            f"/api/v1/buildings/{foreign_building_id}",
            params={"organization_id": str(second_id)},
            headers=headers,
        )
        assert foreign_detail.status_code == 403

        foreign_create = client.post(
            "/api/v1/buildings/",
            headers=headers,
            json={
                "organization_id": str(second_id),
                "building_code": f"API-BAD-{suffix}",
                "name_ar": "محاولة كتابة خارج المؤسسة",
                "number_of_floors": 1,
            },
        )
        assert foreign_create.status_code == 201
        assert foreign_create.json()["organization_id"] == str(first_id)

        own_create = client.post(
            "/api/v1/buildings/",
            headers=headers,
            json={
                "organization_id": str(first_id),
                "building_code": f"API-NEW-{suffix}",
                "name_ar": "مبنى جديد داخل المؤسسة",
                "number_of_floors": 1,
            },
        )
        assert own_create.status_code == 201
    finally:
        if first_id and second_id:
            with SessionLocal() as db:
                db.query(AuditLog).filter(AuditLog.organization_id.in_([first_id, second_id])).delete(synchronize_session=False)
                db.query(Building).filter(Building.organization_id.in_([first_id, second_id])).delete(synchronize_session=False)
                db.query(User).filter(User.organization_id.in_([first_id, second_id])).delete(synchronize_session=False)
                db.query(Organization).filter(Organization.id.in_([first_id, second_id])).delete(synchronize_session=False)
                db.commit()

# Regression: submitted organization IDs are never trusted over the authenticated tenant.
