
from uuid import UUID
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class InventoryItemCreate(BaseModel):
    item_code: str = Field(min_length=1, max_length=50)
    name_ar: str = Field(min_length=1, max_length=200)

    name_en: Optional[str] = None
    name_fr: Optional[str] = None

    category: Optional[str] = None
    unit: str = "piece"

    quantity: Decimal = Field(default=0, ge=0)
    minimum_quantity: Decimal = Field(default=0, ge=0)
    unit_cost: Decimal = Field(default=0, ge=0)


class InventoryItemResponse(InventoryItemCreate):
    id: UUID

    model_config = ConfigDict(from_attributes=True)
