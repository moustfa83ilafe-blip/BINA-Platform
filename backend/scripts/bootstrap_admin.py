"""Create the first tenant administrator from environment variables.

Run after applying migrations:
  python scripts/bootstrap_admin.py
"""
import os
import sys
from app.database import SessionLocal
from app.models import Organization, User
from app.security import hash_password

def required(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise SystemExit(f"Missing required environment variable: {name}")
    return value

def main() -> None:
    code = required("BOOTSTRAP_ORG_CODE")
    org_name = required("BOOTSTRAP_ORG_NAME_AR")
    admin_name = required("BOOTSTRAP_ADMIN_NAME_AR")
    email = required("BOOTSTRAP_ADMIN_EMAIL").lower()
    password = required("BOOTSTRAP_ADMIN_PASSWORD")
    org_type = os.getenv("BOOTSTRAP_ORG_TYPE", "facility_owner")
    if len(password) < 14:
        raise SystemExit("BOOTSTRAP_ADMIN_PASSWORD must contain at least 14 characters")
    with SessionLocal() as db:
        if db.query(Organization).count():
            raise SystemExit("Bootstrap is allowed only when no organization exists")
        if db.query(User).filter(User.email == email).first():
            raise SystemExit("An account with this email already exists")
        try:
            organization = Organization(
                code=code, name_ar=org_name, organization_type=org_type,
                subscription_status="trial", is_active=True,
            )
            db.add(organization)
            db.flush()
            admin = User(
                organization_id=organization.id, full_name_ar=admin_name,
                email=email, password_hash=hash_password(password),
                role="admin", preferred_language="ar", is_active=True,
            )
            db.add(admin)
            db.commit()
            print(f"Created initial administrator for organization {code}.")
        except Exception:
            db.rollback()
            raise

if __name__ == "__main__":
    main()
