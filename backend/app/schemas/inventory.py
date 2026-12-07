
from uuid import UUID
from decimal import Decimal
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class InventoryItemCreate(BaseModel):
    organization_id: UUID

    item_code: str = Field(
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

    unit: Optional[str] = Field(
        default="piece",
        max_length=30
    )

    quantity: Decimal = Field(
        default=Decimal("0"),
        ge=0
    )

    minimum_quantity: Decimal = Field(
        default=Decimal("0"),
        ge=0
    )

    unit_cost: Decimal = Field(
        default=Decimal("0"),
        ge=0
    )


class InventoryItemResponse(InventoryItemCreate):
    id: UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
