"""Provision an additional BINA tenant from a trusted server operator session.

Run inside the API container after the initial bootstrap:
  python scripts/provision_organization.py

This is intentionally not exposed as a public API endpoint.
"""
import os
import sys

from sqlalchemy.exc import IntegrityError

from app.database import SessionLocal
from app.models import Organization, User
from app.security import hash_password


def required(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise SystemExit(f"Missing required environment variable: {name}")
    return value


def main() -> None:
    code = required("PROVISION_ORG_CODE")
    name_ar = required("PROVISION_ORG_NAME_AR")
    organization_type = os.getenv("PROVISION_ORG_TYPE", "facility_owner").strip()
    admin_name = required("PROVISION_ADMIN_NAME_AR")
    email = required("PROVISION_ADMIN_EMAIL").lower()
    password = required("PROVISION_ADMIN_PASSWORD")
    language = os.getenv("PROVISION_ADMIN_LANGUAGE", "ar").strip().lower()

    if len(password) < 14:
        raise SystemExit("PROVISION_ADMIN_PASSWORD must contain at least 14 characters")
    if language not in {"ar", "en", "fr"}:
        raise SystemExit("PROVISION_ADMIN_LANGUAGE must be ar, en or fr")

    with SessionLocal() as db:
        if db.query(Organization.id).filter(Organization.code == code).first():
            raise SystemExit("An organization with this code already exists")
        try:
            organization = Organization(
                code=code,
                name_ar=name_ar,
                name_en=os.getenv("PROVISION_ORG_NAME_EN") or None,
                name_fr=os.getenv("PROVISION_ORG_NAME_FR") or None,
                organization_type=organization_type,
                subscription_status="trial",
                is_active=True,
            )
            db.add(organization)
            db.flush()
            admin = User(
                organization_id=organization.id,
                full_name_ar=admin_name,
                full_name_en=os.getenv("PROVISION_ADMIN_NAME_EN") or None,
                full_name_fr=os.getenv("PROVISION_ADMIN_NAME_FR") or None,
                email=email,
                password_hash=hash_password(password),
                role="admin",
                preferred_language=language,
                is_active=True,
            )
            db.add(admin)
            db.commit()
            print(f"Created tenant {code} and its initial administrator.")
        except IntegrityError:
            db.rollback()
            raise SystemExit("The organization or administrator conflicts with an existing record")


if __name__ == "__main__":
    main()
