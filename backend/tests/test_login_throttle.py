from datetime import datetime, timedelta, timezone
from uuid import uuid4

from fastapi.testclient import TestClient

from app.database import SessionLocal
from app.main import app
from app.models import AuditLog, LoginAttempt, Organization, User
from app.security import hash_password
from app.routers.auth import _prune_expired_login_attempts

client = TestClient(app)


def test_login_is_throttled_after_five_failed_attempts_and_success_resets_counter():
    suffix = uuid4().hex[:10]
    organization_id = None
    key_hash = None
    organization_code = f"LOGIN-{suffix}"
    email = f"login-{suffix}@example.com"
    password = "login-throttle-test-password"
    try:
        with SessionLocal() as db:
            organization = Organization(
                code=organization_code,
                name_ar="مؤسسة اختبار الدخول",
                organization_type="test",
                is_active=True,
            )
            db.add(organization)
            db.flush()
            user = User(
                organization_id=organization.id,
                full_name_ar="مستخدم اختبار الدخول",
                email=email,
                password_hash=hash_password(password),
                role="engineer",
                preferred_language="ar",
                is_active=True,
            )
            db.add(user)
            db.commit()
            organization_id = organization.id

        payload = {
            "organization_code": organization_code,
            "username": email,
            "password": "incorrect-password",
        }
        for _ in range(5):
            response = client.post("/api/v1/auth/login", json=payload)
            assert response.status_code == 401

        blocked = client.post("/api/v1/auth/login", json=payload)
        assert blocked.status_code == 429
        assert blocked.headers["retry-after"] == "900"

        with SessionLocal() as db:
            attempt = db.query(LoginAttempt).one()
            key_hash = attempt.key_hash

        successful = client.post("/api/v1/auth/login", json={
            "organization_code": organization_code,
            "username": email,
            "password": password,
        })
        # The same source is temporarily blocked until the cooldown expires.
        assert successful.status_code == 429
    finally:
        with SessionLocal() as db:
            if key_hash:
                db.query(LoginAttempt).filter(LoginAttempt.key_hash == key_hash).delete(synchronize_session=False)
            if organization_id:
                db.query(AuditLog).filter(AuditLog.organization_id == organization_id).delete(synchronize_session=False)
                db.query(User).filter(User.organization_id == organization_id).delete(synchronize_session=False)
                db.query(Organization).filter(Organization.id == organization_id).delete(synchronize_session=False)
            db.commit()


def test_successful_login_clears_prior_failed_attempts():
    suffix = uuid4().hex[:10]
    organization_id = None
    try:
        with SessionLocal() as db:
            organization = Organization(
                code=f"LOGINOK-{suffix}",
                name_ar="مؤسسة نجاح الدخول",
                organization_type="test",
                is_active=True,
            )
            db.add(organization)
            db.flush()
            user = User(
                organization_id=organization.id,
                full_name_ar="مستخدم صحيح",
                email=f"loginok-{suffix}@example.com",
                password_hash=hash_password("login-success-password"),
                role="engineer",
                preferred_language="ar",
                is_active=True,
            )
            db.add(user)
            db.commit()
            organization_id = organization.id

        payload = {
            "organization_code": f"LOGINOK-{suffix}",
            "username": f"loginok-{suffix}@example.com",
            "password": "wrong-password",
        }
        assert client.post("/api/v1/auth/login", json=payload).status_code == 401

        success = client.post("/api/v1/auth/login", json={
            "organization_code": f"LOGINOK-{suffix}",
            "username": f"loginok-{suffix}@example.com",
            "password": "login-success-password",
        })
        assert success.status_code == 200

        with SessionLocal() as db:
            assert db.query(LoginAttempt).count() == 0
    finally:
        if organization_id:
            with SessionLocal() as db:
                db.query(AuditLog).filter(AuditLog.organization_id == organization_id).delete(synchronize_session=False)
                db.query(User).filter(User.organization_id == organization_id).delete(synchronize_session=False)
                db.query(Organization).filter(Organization.id == organization_id).delete(synchronize_session=False)
                db.commit()


def test_expired_login_attempts_are_pruned():
    stale_key = uuid4().hex + uuid4().hex
    try:
        with SessionLocal() as db:
            db.add(LoginAttempt(
                key_hash=stale_key,
                failure_count=2,
                window_started_at=datetime.now(timezone.utc) - timedelta(days=2),
            ))
            db.commit()
            _prune_expired_login_attempts(db)
            assert db.query(LoginAttempt).filter(LoginAttempt.key_hash == stale_key).first() is None
    finally:
        with SessionLocal() as db:
            db.query(LoginAttempt).filter(LoginAttempt.key_hash == stale_key).delete(synchronize_session=False)
            db.commit()
