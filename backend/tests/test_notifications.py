from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import app
from app.database import SessionLocal
from app.models import AuditLog, Notification, NotificationEmailOutbox, Organization, User
from app.security import hash_password

client = TestClient(app)


def test_notification_inbox_is_private_and_supports_read_actions():
    suffix = uuid4().hex[:10]
    organization_id = None
    user_id = None
    other_user_id = None
    try:
        with SessionLocal() as db:
            organization = Organization(
                code=f"NOTIF-{suffix}", name_ar="مؤسسة الإشعارات",
                organization_type="test", is_active=True,
            )
            db.add(organization)
            db.flush()
            user = User(
                organization_id=organization.id,
                full_name_ar="مستخدم الإشعارات",
                email=f"notify-{suffix}@example.com",
                password_hash=hash_password("notification-test-password"),
                role="staff",
                preferred_language="ar",
                is_active=True,
            )
            other_user = User(
                organization_id=organization.id,
                full_name_ar="مستخدم آخر",
                email=f"other-{suffix}@example.com",
                password_hash=hash_password("notification-test-password"),
                role="staff",
                preferred_language="ar",
                is_active=True,
            )
            db.add_all([user, other_user])
            db.flush()
            first = Notification(
                organization_id=organization.id, user_id=user.id,
                title_ar="إشعار تجريبي", message="تم إنشاء طلب صيانة",
                notification_type="maintenance", is_read=False,
            )
            second = Notification(
                organization_id=organization.id, user_id=other_user.id,
                title_ar="خاص بمستخدم آخر", message="محتوى خاص",
                notification_type="system", is_read=False,
            )
            db.add_all([first, second])
            db.commit()
            organization_id, user_id, other_user_id = organization.id, user.id, other_user.id
            notification_id = str(first.id)
            email = user.email

        login = client.post("/api/v1/auth/login", json={
            "organization_code": f"NOTIF-{suffix}",
            "username": email,
            "password": "notification-test-password",
        })
        assert login.status_code == 200
        headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

        count = client.get("/api/v1/notifications/unread-count", headers=headers)
        assert count.status_code == 200
        assert count.json()["unread_count"] == 1

        inbox = client.get("/api/v1/notifications/", headers=headers)
        assert inbox.status_code == 200
        assert len(inbox.json()) == 1
        assert inbox.json()[0]["title_ar"] == "إشعار تجريبي"

        marked = client.patch(f"/api/v1/notifications/{notification_id}/read", headers=headers)
        assert marked.status_code == 200
        assert marked.json()["is_read"] is True

        all_read = client.post("/api/v1/notifications/read-all", headers=headers)
        assert all_read.status_code == 200
        assert all_read.json()["updated"] == 0

        forbidden = client.patch(
            f"/api/v1/notifications/{uuid4()}/read", headers=headers
        )
        assert forbidden.status_code == 404
    finally:
        if organization_id:
            with SessionLocal() as db:
                db.info.update(organization_id=organization_id, user_role="admin")
                db.query(Notification).filter(Notification.organization_id == organization_id).delete(synchronize_session=False)
                db.info.clear()
                db.query(AuditLog).filter(AuditLog.organization_id == organization_id).delete(synchronize_session=False)
                db.query(User).filter(User.organization_id == organization_id).delete(synchronize_session=False)
                db.query(Organization).filter(Organization.id == organization_id).delete(synchronize_session=False)
                db.commit()


def test_system_notifications_are_created_only_for_active_tenant_roles():
    from app.notification_service import notify_roles

    suffix = uuid4().hex[:10]
    with SessionLocal() as db:
        organization = Organization(
            code=f"SYSNOT-{suffix}", name_ar="اختبار إشعارات النظام",
            organization_type="test", is_active=True,
        )
        db.add(organization)
        db.flush()
        admin = User(
            organization_id=organization.id, full_name_ar="مدير",
            email=f"admin-{suffix}@example.com",
            password_hash=hash_password("notification-test-password"),
            role="admin", preferred_language="ar", is_active=True,
        )
        engineer = User(
            organization_id=organization.id, full_name_ar="مهندس",
            email=f"engineer-{suffix}@example.com",
            password_hash=hash_password("notification-test-password"),
            role="engineer", preferred_language="ar", is_active=True,
        )
        staff = User(
            organization_id=organization.id, full_name_ar="موظف",
            email=f"staff-{suffix}@example.com",
            password_hash=hash_password("notification-test-password"),
            role="staff", preferred_language="ar", is_active=True,
        )
        db.add_all([admin, engineer, staff])
        db.flush()
        db.info.update(
            organization_id=organization.id,
            user_id=staff.id,
            user_role="staff",
        )
        created = notify_roles(
            db, organization.id, {"admin", "engineer"},
            title_ar="طلب صيانة جديد",
            message="تم تسجيل طلب جديد",
            notification_type="maintenance_created",
        )
        assert created == 2
        db.commit()
        delivered = db.query(Notification).filter(
            Notification.organization_id == organization.id,
            Notification.notification_type == "maintenance_created",
        ).all()
        assert {item.user_id for item in delivered} == {admin.id, engineer.id}
        assert all(item.is_read is False for item in delivered)
        assert all(item.title_en == "New maintenance request" for item in delivered)
        assert all(item.title_fr == "Nouvelle demande de maintenance" for item in delivered)
        db.info.clear()
        db.query(Notification).filter(Notification.organization_id == organization.id).delete(synchronize_session=False)
        db.query(AuditLog).filter(AuditLog.organization_id == organization.id).delete(synchronize_session=False)
        db.query(User).filter(User.organization_id == organization.id).delete(synchronize_session=False)
        db.query(Organization).filter(Organization.id == organization.id).delete(synchronize_session=False)
        db.commit()


def test_notification_message_bodies_are_localized_and_keep_record_identifiers():
    from app.notification_service import _localized_message

    english, french = _localized_message(
        "maintenance_created",
        "تم تسجيل طلب الصيانة رقم MR-204: تسرب مياه",
    )
    assert english == "Maintenance request MR-204 was registered: تسرب مياه"
    assert french == "La demande de maintenance MR-204 a été enregistrée : تسرب مياه"

    english, french = _localized_message(
        "inventory_low_stock",
        "انخفض رصيد الصنف OFOQ-INV-01 إلى 4، والحد الأدنى 5.",
    )
    assert english == "Item OFOQ-INV-01 stock is now 4; minimum level is 5."
    assert french == "Le stock de l'article OFOQ-INV-01 est maintenant de 4 ; le seuil minimum est de 5."

    english, french = _localized_message("record_deleted", "untranslated body")
    assert "record was deleted" in english
    assert "a été supprimé" in french


def test_notification_email_is_persisted_in_outbox_with_notification_transaction():
    from app.notification_service import notify_users

    suffix = uuid4().hex[:10]
    with SessionLocal() as db:
        organization = Organization(
            code=f"EMAILNOT-{suffix}", name_ar="اختبار البريد",
            organization_type="test", is_active=True,
        )
        db.add(organization)
        db.flush()
        user = User(
            organization_id=organization.id,
            full_name_ar="مستلم البريد",
            email=f"email-{suffix}@example.com",
            password_hash=hash_password("notification-test-password"),
            role="admin",
            preferred_language="fr",
            is_active=True,
        )
        db.add(user)
        db.flush()
        db.info.update(
            organization_id=organization.id,
            user_id=user.id,
            user_role="admin",
        )
        created = notify_users(
            db, organization.id, [user.id],
            title_ar="طلب صيانة جديد",
            message="تم تسجيل طلب الصيانة رقم MR-EMAIL: اختبار",
            notification_type="maintenance_created",
        )
        assert created == 1
        # SessionLocal disables autoflush; explicitly flush to verify both rows
        # are persisted in the same transaction before commit.
        db.flush()
        assert db.query(NotificationEmailOutbox).filter_by(
            organization_id=organization.id
        ).count() == 1
        db.commit()
        job = db.query(NotificationEmailOutbox).filter_by(
            organization_id=organization.id
        ).one()
        assert job.recipient == user.email
        assert job.language == "fr"
        assert job.title == "Nouvelle demande de maintenance"
        assert job.status == "queued"
        assert job.attempts == 0

        db.info.clear()
        db.query(Notification).filter(Notification.organization_id == organization.id).delete(synchronize_session=False)
        db.query(AuditLog).filter(AuditLog.organization_id == organization.id).delete(synchronize_session=False)
        db.query(User).filter(User.organization_id == organization.id).delete(synchronize_session=False)
        db.query(Organization).filter(Organization.id == organization.id).delete(synchronize_session=False)
        db.commit()


def test_notification_email_delivery_does_not_raise_when_smtp_fails(monkeypatch):
    from app import notification_service

    monkeypatch.setattr(notification_service.settings, "email_provider", "smtp")
    monkeypatch.setattr(notification_service.settings, "smtp_enabled", True)
    monkeypatch.setattr(notification_service.settings, "smtp_username", "sender@example.com")
    monkeypatch.setattr(notification_service.settings, "smtp_password", "test-secret")
    monkeypatch.setattr(notification_service.settings, "smtp_from_email", "")
    monkeypatch.setattr(notification_service.smtplib, "SMTP_SSL", lambda *args, **kwargs: (_ for _ in ()).throw(OSError("offline")))
    assert notification_service._send_notification_email(
        "recipient@example.com", "en", "Test", "Test message"
    ) is False



def test_brevo_email_uses_https_api_and_tenant_recipient(monkeypatch):
    import json
    from app import notification_service

    captured = {}

    class FakeResponse:
        status = 201
        def getcode(self):
            return self.status
        def __enter__(self):
            return self
        def __exit__(self, *args):
            return False

    def fake_urlopen(request, timeout):
        captured["url"] = request.full_url
        captured["method"] = request.method
        captured["headers"] = request.headers
        captured["payload"] = json.loads(request.data.decode("utf-8"))
        captured["timeout"] = timeout
        return FakeResponse()

    monkeypatch.setattr(notification_service.settings, "email_provider", "brevo")
    monkeypatch.setattr(notification_service.settings, "brevo_api_key", "test-api-key-never-log")
    monkeypatch.setattr(notification_service.settings, "brevo_sender_email", "verified@example.com")
    monkeypatch.setattr(notification_service.settings, "brevo_sender_name", "BINA Test")
    monkeypatch.setattr(notification_service.urllib.request, "urlopen", fake_urlopen)

    sent = notification_service._send_notification_email(
        "tenant-user@example.com", "en", "Maintenance request", "A new request was created"
    )

    assert sent is True
    assert captured["url"] == "https://api.brevo.com/v3/smtp/email"
    assert captured["method"] == "POST"
    assert captured["headers"]["Api-key"] == "test-api-key-never-log"
    assert captured["payload"]["sender"] == {
        "name": "BINA Test", "email": "verified@example.com"
    }
    assert captured["payload"]["to"] == [{"email": "tenant-user@example.com"}]
    assert captured["payload"]["subject"] == "BINA notification: Maintenance request"
    assert captured["timeout"] == notification_service.settings.email_api_timeout_seconds


def test_brevo_email_failure_is_isolated_and_does_not_log_api_key(monkeypatch, caplog):
    from app import notification_service
    import urllib.error

    api_key = "test-api-key-do-not-log"
    monkeypatch.setattr(notification_service.settings, "email_provider", "brevo")
    monkeypatch.setattr(notification_service.settings, "brevo_api_key", api_key)
    monkeypatch.setattr(notification_service.settings, "brevo_sender_email", "verified@example.com")

    def fail_request(*args, **kwargs):
        raise urllib.error.URLError("network unavailable")

    monkeypatch.setattr(notification_service.urllib.request, "urlopen", fail_request)
    assert notification_service._send_notification_email(
        "tenant-user@example.com", "ar", "اختبار", "رسالة"
    ) is False
    assert api_key not in caplog.text


def test_email_provider_disabled_does_not_attempt_smtp_or_http(monkeypatch):
    from app import notification_service

    def unexpected(*args, **kwargs):
        raise AssertionError("No email transport should be called")

    monkeypatch.setattr(notification_service.settings, "email_provider", "disabled")
    monkeypatch.setattr(notification_service.smtplib, "SMTP_SSL", unexpected)
    monkeypatch.setattr(notification_service.urllib.request, "urlopen", unexpected)
    assert notification_service._send_notification_email(
        "tenant-user@example.com", "en", "Test", "Body"
    ) is False
