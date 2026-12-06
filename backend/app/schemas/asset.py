
from uuid import UUID
from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class AssetCreate(BaseModel):
    organization_id: UUID

    building_id: Optional[UUID] = None
    space_id: Optional[UUID] = None

    asset_code: str = Field(
        min_length=1,
        max_length=80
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

    category: Optional[str] = Field(
        default=None,
        max_length=100
    )

    manufacturer: Optional[str] = Field(
        default=None,
        max_length=150
    )

    model: Optional[str] = Field(
        default=None,
        max_length=150
    )

    serial_number: Optional[str] = Field(
        default=None,
        max_length=150
    )

    purchase_date: Optional[date] = None
    warranty_expiry: Optional[date] = None
    installation_date: Optional[date] = None

    asset_status: str = "operational"
    criticality: str = "medium"

    notes: Optional[str] = None


class AssetResponse(BaseModel):
    id: UUID
    organization_id: UUID

    building_id: Optional[UUID]
    space_id: Optional[UUID]

    asset_code: str

    name_ar: str
    name_en: Optional[str]
    name_fr: Optional[str]

    category: Optional[str]
    manufacturer: Optional[str]
    model: Optional[str]
    serial_number: Optional[str]

    purchase_date: Optional[date]
    warranty_expiry: Optional[date]
    installation_date: Optional[date]

    asset_status: str
    criticality: str
    notes: Optional[str]

    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
