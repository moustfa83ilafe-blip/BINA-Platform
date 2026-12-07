
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.database import get_db
from app.models import Organization
from app.schemas.organization import (
    OrganizationCreate,
    OrganizationResponse
)

router = APIRouter(
    prefix="/organizations",
    tags=["Organizations"]
)


@router.post(
    "/",
    response_model=OrganizationResponse,
    status_code=201
)
def create_organization(
    data: OrganizationCreate,
    db: Session = Depends(get_db)
):
    existing = db.query(Organization).filter(
        Organization.code == data.code
    ).first()

    if existing is not None:
        raise HTTPException(
            status_code=409,
            detail="Organization code already exists"
        )

    organization = Organization(**data.model_dump())

    db.add(organization)

    try:
        db.commit()
        db.refresh(organization)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Organization code already exists"
        )

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Database error while creating organization"
        )

    return organization


@router.get(
    "/",
    response_model=list[OrganizationResponse]
)
def get_organizations(
    db: Session = Depends(get_db)
):
    return db.query(Organization).order_by(
        Organization.created_at.desc()
    ).all()


@router.get(
    "/{organization_id}",
    response_model=OrganizationResponse
)
def get_organization(
    organization_id: UUID,
    db: Session = Depends(get_db)
):
    organization = db.query(Organization).filter(
        Organization.id == organization_id
    ).first()

    if organization is None:
        raise HTTPException(
            status_code=404,
            detail="Organization not found"
        )

    return organization
