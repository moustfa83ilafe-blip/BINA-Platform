from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import Organization, User
from app.schemas.organization import OrganizationResponse

router = APIRouter(prefix="/organizations", tags=["Organizations"])


@router.get("/", response_model=list[OrganizationResponse])
def get_organizations(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return db.query(Organization).filter(
        Organization.id == user.organization_id
    ).order_by(Organization.created_at.desc()).all()


@router.get("/{organization_id}", response_model=OrganizationResponse)
def get_organization(
    organization_id: UUID,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    organization = db.query(Organization).filter(
        Organization.id == organization_id,
        Organization.id == user.organization_id,
    ).first()
    if organization is None:
        raise HTTPException(status_code=404, detail="Organization not found")
    return organization
