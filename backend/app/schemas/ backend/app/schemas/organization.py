from uuid import UUID
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class OrganizationCreate(BaseModel):
    code: str = Field(
        min_length=1,
        max_length=50
    )

    name_ar: str = Field(
        min_length=1,
        max_length=200
    )

    name_en: Optional[str] = Field(
        default=None,
        max_length=200
    )

    name_fr: Optional[str] = Field(
        default=None,
        max_length=200
    )

    organization_type: str = Field(
        min_length=1,
        max_length=50
    )

    email: Optional[str] = Field(
        default=None,
        max_length=150
    )

    phone: Optional[str] = Field(
        default=None,
        max_length=30
    )

    address_ar: Optional[str] = None
    address_en: Optional[str] = None
    address_fr: Optional[str] = None

    country: Optional[str] = Field(
        default=None,
        max_length=100
    )

    subscription_status: str = Field(
        default="trial",
        max_length=30
    )

    is_active: bool = True


class OrganizationResponse(BaseModel):
    id: UUID
    code: str

    name_ar: str
    name_en: Optional[str]
    name_fr: Optional[str]

    organization_type: str

    email: Optional[str]
    phone: Optional[str]

    address_ar: Optional[str]
    address_en: Optional[str]
    address_fr: Optional[str]

    country: Optional[str]

    subscription_status: str
    is_active: bool

    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
