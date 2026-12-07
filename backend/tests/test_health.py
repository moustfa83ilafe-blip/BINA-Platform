from fastapi.testclient import TestClient
from app.main import app
from sqlalchemy import inspect
from app.database import engine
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
    assert "/api/v1/records/{resource}/{record_id}" in schema["paths"]

def test_initial_migration_created_core_tables():
    inspector = inspect(engine)
    tables = set(inspector.get_table_names(schema="bina"))
    assert {"organizations", "users", "buildings", "assets", "maintenance_requests", "work_orders", "inventory_items", "contracts"}.issubset(tables)

def test_user_management_and_record_mutations_require_authentication():
    assert client.get("/api/v1/users/").status_code == 401
    assert client.put("/api/v1/records/buildings/00000000-0000-0000-0000-000000000001", json={}).status_code == 401
