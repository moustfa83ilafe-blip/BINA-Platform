from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.config import settings
from app.database import get_db
from app.dependencies import get_current_user
from app.models import Organization, User
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse, UserResponse
from app.security import create_access_token, hash_password, verify_password

router = APIRouter(prefix="/auth", tags=["Authentication"])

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
def login(data: LoginRequest, db: Session = Depends(get_db)):
    org = db.query(Organization).filter(Organization.code == data.organization_code, Organization.is_active.is_(True)).first()
    user = None if org is None else db.query(User).filter(User.organization_id == org.id, User.email == str(data.username).lower(), User.is_active.is_(True)).first()
    if user is None or not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Incorrect organization, email or password", headers={"WWW-Authenticate": "Bearer"})
    user.last_login = datetime.now(timezone.utc); db.commit()
    token = create_access_token(str(user.id), str(user.organization_id), user.role)
    return TokenResponse(access_token=token, expires_in=settings.access_token_expire_minutes * 60, user=user)

@router.get("/me", response_model=UserResponse)
def me(user: User = Depends(get_current_user)): return user
