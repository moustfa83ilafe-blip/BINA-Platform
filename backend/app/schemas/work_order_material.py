from pydantic import BaseModel, ConfigDict, Field
from uuid import UUID
from decimal import Decimal
from datetime import datetime


class WorkOrderMaterialCreate(BaseModel):
    work_order_id: UUID
    inventory_item_id: UUID
    quantity_used: Decimal = Field(gt=0)
    unit_cost: Decimal = Field(default=Decimal("0"), ge=0)


class WorkOrderMaterialResponse(BaseModel):
    id: UUID
    work_order_id: UUID
    inventory_item_id: UUID
    quantity_used: Decimal
    unit_cost: Decimal
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
