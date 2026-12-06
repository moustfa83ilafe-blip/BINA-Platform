
from uuid import UUID
from decimal import Decimal
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class SpaceCreate(BaseModel):
    building_id: UUID

    parent_space_id: Optional[UUID] = None

    space_code: str = Field(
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

    space_type: Optional[str] = Field(
        default=None,
        max_length=50
    )

    floor_number: Optional[int] = None

    area: Optional[Decimal] = Field(
        default=None,
        ge=0
    )


class SpaceResponse(SpaceCreate):
    id: UUID
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
