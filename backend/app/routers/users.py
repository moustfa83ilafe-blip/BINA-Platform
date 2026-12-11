from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import require_roles
from app.models import User
from app.notification_service import notify_roles, notify_users
from app.schemas.user import ALLOWED_ROLES, UserAdminResponse, UserCreate, UserUpdate
from app.security import hash_password

router = APIRouter(prefix="/users", tags=["User Management"])

@router.get("/", response_model=list[UserAdminResponse])
def list_users(db: Session = Depends(get_db), admin: User = Depends(require_roles("admin", "manager"))):
    return db.query(User).filter(User.organization_id == admin.organization_id).order_by(User.created_at.desc()).all()

@router.post("/", response_model=UserAdminResponse, status_code=status.HTTP_201_CREATED)
def create_user(data: UserCreate, db: Session = Depends(get_db), admin: User = Depends(require_roles("admin", "manager"))):
    if data.role not in ALLOWED_ROLES:
        raise HTTPException(status_code=422, detail="Invalid role")
    if data.role == "admin" and admin.role != "admin":
        raise HTTPException(status_code=403, detail="Only an administrator can create another administrator")
    user = User(
        organization_id=admin.organization_id,
        full_name_ar=data.full_name_ar,
        full_name_en=data.full_name_en,
        email=str(data.email).lower(),
        password_hash=hash_password(data.password),
        phone=data.phone,
        role=data.role,
        preferred_language=data.preferred_language,
        is_active=True,
    )
    db.add(user)
    try:
        db.flush()
        notify_roles(
            db, admin.organization_id, {"admin", "manager"}, exclude_user_id=admin.id,
            title_ar="إضافة مستخدم جديد",
            message=f"تم إنشاء حساب جديد للمستخدم {user.full_name_ar} بصلاحية {user.role}.",
            notification_type="user_created",
        )
        notify_users(
            db, admin.organization_id, [user.id],
            title_ar="تم إنشاء حسابك في BINA",
            message="تم إنشاء حسابك بنجاح. يمكنك تسجيل الدخول وفق الصلاحيات الممنوحة لك.",
            notification_type="account_created",
        )
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Email already exists in this organization")
    return user

@router.patch("/{user_id}", response_model=UserAdminResponse)
def update_user(user_id: UUID, data: UserUpdate, db: Session = Depends(get_db), admin: User = Depends(require_roles("admin", "manager"))):
    user = db.query(User).filter(User.id == user_id, User.organization_id == admin.organization_id).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    if admin.role != "admin" and user.role == "admin":
        raise HTTPException(status_code=403, detail="Only an administrator can manage administrator accounts")
    changes = data.model_dump(exclude_unset=True)
    for required_field in ("full_name_ar", "email", "role", "preferred_language", "is_active"):
        if required_field in changes and changes[required_field] is None:
            raise HTTPException(status_code=422, detail=f"{required_field} cannot be null")
    if "role" in changes and changes["role"] not in ALLOWED_ROLES:
        raise HTTPException(status_code=422, detail="Invalid role")
    if changes.get("role") == "admin" and admin.role != "admin":
        raise HTTPException(status_code=403, detail="Only an administrator can assign administrator role")
    if user.id == admin.id and (changes.get("is_active") is False or changes.get("role") not in (None, "admin")):
        raise HTTPException(status_code=400, detail="You cannot deactivate or demote your own account")
    if user.role == "admin" and (changes.get("is_active") is False or changes.get("role") not in (None, "admin")):
        other_admins = db.query(User).filter(User.organization_id == admin.organization_id, User.role == "admin", User.is_active.is_(True), User.id != user.id).count()
        if other_admins == 0:
            raise HTTPException(status_code=409, detail="The organization must retain at least one active administrator")
    password = changes.pop("password", None)
    if password:
        user.password_hash = hash_password(password)
    if "email" in changes and changes["email"] is not None:
        changes["email"] = str(changes["email"]).lower()
    for key, value in changes.items():
        setattr(user, key, value)
    if changes or password:
        notify_roles(
            db, admin.organization_id, {"admin", "manager"}, exclude_user_id=admin.id,
            title_ar="تحديث حساب مستخدم",
            message=f"تم تحديث بيانات أو صلاحيات المستخدم {user.full_name_ar}.",
            notification_type="user_updated",
        )
        if user.is_active:
            notify_users(
                db, admin.organization_id, [user.id],
                title_ar="تم تحديث حسابك",
                message="تم تحديث بيانات حسابك أو صلاحياته. يرجى مراجعة الصلاحيات الحالية.",
                notification_type="account_updated",
            )
    try:
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Email already exists in this organization")
    return user
