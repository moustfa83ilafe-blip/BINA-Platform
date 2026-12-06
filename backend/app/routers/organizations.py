
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Organization

router = APIRouter(
    prefix="/organizations",
    tags=["Organizations"]
)


@router.get("/")
def get_organizations(db: Session = Depends(get_db)):
    return db.query(Organization).all()


@router.get("/{organization_id}")
def get_organization(
    organization_id: str,
    db: Session = Depends(get_db)
):
    organization = db.query(Organization).filter(
        Organization.id == organization_id
    ).first()

    if not organization:
        raise HTTPException(
            status_code=404,
            detail="Organization not found"
        )

    return organization
