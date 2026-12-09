import hashlib
import hmac
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.config import settings
from app.database import get_db
from app.dependencies import get_current_user
from app.models import Organization, User
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse, UserResponse
from app.security import create_access_token, hash_password, verify_password

router = APIRouter(prefix="/auth", tags=["Authentication"])

LOGIN_WINDOW_MINUTES = 15
LOGIN_MAX_FAILURES = 5
LOGIN_BLOCK_MINUTES = 15


def _login_key(data: LoginRequest, request: Request) -> str:
    client_ip = request.client.host if request.client else "unknown"
    identity = "|".join((
        data.organization_code.strip().lower(),
        str(data.username).strip().lower(),
        client_ip,
    ))
    return hmac.new(settings.jwt_secret_key.encode("utf-8"), identity.encode("utf-8"), hashlib.sha256).hexdigest()


def _prune_expired_login_attempts(db: Session) -> None:
    db.execute(text("""
        DELETE FROM bina.login_attempts
        WHERE window_started_at < NOW() - INTERVAL '24 hours'
    """))
    db.commit()


def _login_is_blocked(db: Session, key_hash: str) -> bool:
    row = db.execute(text("""
        SELECT blocked_until
        FROM bina.login_attempts
        WHERE key_hash = :key_hash AND blocked_until > NOW()
    """), {"key_hash": key_hash}).first()
    return row is not None


def _record_failed_login(db: Session, key_hash: str) -> None:
    db.execute(text("""
        INSERT INTO bina.login_attempts
            (key_hash, failure_count, window_started_at, blocked_until)
        VALUES (:key_hash, 1, NOW(), NULL)
        ON CONFLICT (key_hash) DO UPDATE SET
            failure_count = CASE
                WHEN login_attempts.window_started_at < NOW() - INTERVAL '15 minutes' THEN 1
                ELSE login_attempts.failure_count + 1
            END,
            window_started_at = CASE
                WHEN login_attempts.window_started_at < NOW() - INTERVAL '15 minutes' THEN NOW()
                ELSE login_attempts.window_started_at
            END,
            blocked_until = CASE
                WHEN login_attempts.window_started_at < NOW() - INTERVAL '15 minutes' THEN NULL
                WHEN login_attempts.failure_count + 1 >= 5 THEN NOW() + INTERVAL '15 minutes'
                ELSE login_attempts.blocked_until
            END
    """), {"key_hash": key_hash})
    db.commit()


def _clear_login_failures(db: Session, key_hash: str) -> None:
    db.execute(text("DELETE FROM bina.login_attempts WHERE key_hash = :key_hash"), {"key_hash": key_hash})
    db.commit()


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(data: RegisterRequest, db: Session = Depends(get_db)):
    if not settings.allow_public_registration:
        raise HTTPException(status_code=403, detail="Public registration is disabled")
    if db.query(Organization.id).limit(1).first() is not None:
        raise HTTPException(status_code=403, detail="Initial public registration is closed; use the administrator onboarding process")
    if db.query(Organization).filter(Organization.code == data.organization_code).first():
        raise HTTPException(status_code=409, detail="Organization code already exists")
    try:
        org = Organization(code=data.organization_code, name_ar=data.organization_name_ar, name_en=data.organization_name_en, organization_type=data.organization_type)
        db.add(org); db.flush()
        user = User(organization_id=org.id, full_name_ar=data.full_name_ar, email=str(data.email).lower(), password_hash=hash_password(data.password), role="admin", preferred_language="ar", is_active=True)
        db.add(user); db.commit(); db.refresh(user)
    except IntegrityError:
        db.rollback(); raise HTTPException(status_code=409, detail="Organization or account already exists")
    token = create_access_token(str(user.id), str(user.organization_id), user.role)
    return TokenResponse(access_token=token, expires_in=settings.access_token_expire_minutes * 60, user=user)


@router.post("/login", response_model=TokenResponse)
def login(data: LoginRequest, request: Request, db: Session = Depends(get_db)):
    key_hash = _login_key(data, request)
    _prune_expired_login_attempts(db)
    if _login_is_blocked(db, key_hash):
        raise HTTPException(
            status_code=429,
            detail="Too many failed login attempts. Try again in 15 minutes.",
            headers={"Retry-After": str(LOGIN_BLOCK_MINUTES * 60)},
        )

    org = db.query(Organization).filter(Organization.code == data.organization_code, Organization.is_active.is_(True)).first()
    user = None if org is None else db.query(User).filter(User.organization_id == org.id, User.email == str(data.username).lower(), User.is_active.is_(True)).first()
    if user is None or not verify_password(data.password, user.password_hash):
        _record_failed_login(db, key_hash)
        raise HTTPException(status_code=401, detail="Incorrect organization, email or password", headers={"WWW-Authenticate": "Bearer"})

    _clear_login_failures(db, key_hash)
    user.last_login = datetime.now(timezone.utc); db.commit()
    token = create_access_token(str(user.id), str(user.organization_id), user.role)
    return TokenResponse(access_token=token, expires_in=settings.access_token_expire_minutes * 60, user=user)


@router.get("/me", response_model=UserResponse)
def me(user: User = Depends(get_current_user)): return user
