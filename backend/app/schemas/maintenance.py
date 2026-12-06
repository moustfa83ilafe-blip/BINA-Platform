
from uuid import UUID
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class MaintenanceRequestCreate(BaseModel):
    building_id: UUID
    asset_id: Optional[UUID] = None
    reported_by: Optional[UUID] = None

    request_number: str = Field(min_length=1, max_length=50)
    title: str = Field(min_length=1, max_length=200)
    description: Optional[str] = None

    priority: str = "medium"
    status: str = "open"


class MaintenanceRequestResponse(MaintenanceRequestCreate):
    id: UUID

    model_config = ConfigDict(from_attributes=True)
