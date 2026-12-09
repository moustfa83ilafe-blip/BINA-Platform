
from uuid import UUID
from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class WorkOrderCreate(BaseModel):
    organization_id: UUID
    request_id: Optional[UUID] = None
    building_id: UUID
    asset_id: Optional[UUID] = None
    assigned_to: Optional[UUID] = None

    work_order_number: str = Field(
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

    work_type: str = Field(
        min_length=1,
        max_length=40
    )

    priority: str = "normal"
    status: str = "pending"

    scheduled_start: Optional[datetime] = None
    scheduled_end: Optional[datetime] = None
    actual_start: Optional[datetime] = None
    actual_end: Optional[datetime] = None

    labor_cost: Decimal = Field(
        default=Decimal("0"),
        ge=0
    )
    additional_material_cost: Decimal = Field(
        default=Decimal("0"),
        ge=0
    )


class WorkOrderResponse(BaseModel):
    id: UUID
    organization_id: UUID
    request_id: Optional[UUID]
    building_id: UUID
    asset_id: Optional[UUID]
    assigned_to: Optional[UUID]

    work_order_number: str

    title_ar: str
    title_en: Optional[str]
    title_fr: Optional[str]

    description: Optional[str]
    work_type: str
    priority: str
    status: str

    scheduled_start: Optional[datetime]
    scheduled_end: Optional[datetime]
    actual_start: Optional[datetime]
    actual_end: Optional[datetime]

    labor_cost: Decimal
    material_cost: Decimal
    additional_material_cost: Decimal

    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
