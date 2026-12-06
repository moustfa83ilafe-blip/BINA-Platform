
from uuid import UUID
from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class WorkOrderCreate(BaseModel):
    request_id: Optional[UUID] = None
    building_id: UUID
    asset_id: Optional[UUID] = None
    assigned_to: Optional[UUID] = None

    work_order_number: str = Field(min_length=1, max_length=50)
    title: str = Field(min_length=1, max_length=200)
    description: Optional[str] = None

    priority: str = "medium"
    status: str = "pending"
    scheduled_date: Optional[date] = None


class WorkOrderResponse(WorkOrderCreate):
    id: UUID
    completed_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
