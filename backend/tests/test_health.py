from fastapi.testclient import TestClient
from app.main import app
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
