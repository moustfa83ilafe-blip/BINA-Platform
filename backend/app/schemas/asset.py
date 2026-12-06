
from uuid import UUID
from datetime import date
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class AssetCreate(BaseModel):
    building_id: UUID
    space_id: Optional[UUID] = None

    asset_code: str = Field(min_length=1, max_length=50)
    name_ar: str = Field(min_length=1, max_length=200)

    name_en: Optional[str] = None
    name_fr: Optional[str] = None

    category: Optional[str] = None
    manufacturer: Optional[str] = None
    model_number: Optional[str] = None
    serial_number: Optional[str] = None

    purchase_date: Optional[date] = None
    warranty_expiry: Optional[date] = None

    asset_status: str = "operational"


class AssetResponse(AssetCreate):
    id: UUID

    model_config = ConfigDict(from_attributes=True)
  
