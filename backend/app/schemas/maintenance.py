
from uuid import UUID
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class MaintenanceRequestCreate(BaseModel):
    organization_id: UUID
    building_id: UUID
    asset_id: Optional[UUID] = None
    requester_id: UUID

    request_number: str = Field(
        min_length=1,
        max_length=50
    )

    title_ar: str = Field(
        min_length=1,
        max_length=250
    )

    title_en: Optional[str] = Field(
        default=None,
        max_length=250
    )

    title_fr: Optional[str] = Field(
        default=None,
        max_length=250
    )

    description: Optional[str] = None

    priority: str = "normal"
    request_status: str = "open"


class MaintenanceRequestResponse(BaseModel):
    id: UUID
    organization_id: UUID
    building_id: UUID
    asset_id: Optional[UUID]
    requester_id: UUID

    request_number: str

    title_ar: str
    title_en: Optional[str]
    title_fr: Optional[str]

    description: Optional[str]

    priority: str
    request_status: str

    requested_at: datetime

    model_config = ConfigDict(from_attributes=True)
