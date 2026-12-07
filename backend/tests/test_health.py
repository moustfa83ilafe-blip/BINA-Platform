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
    assert {"organizations", "users", "buildings", "assets", "maintenance_requests", "work_orders", "inventory_items", "contracts"}.issubset(tables)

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
