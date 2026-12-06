
from uuid import UUID
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class SpaceCreate(BaseModel):
    building_id: UUID
    parent_space_id: Optional[UUID] = None

    space_code: str = Field(min_length=1, max_length=50)
    name_ar: str = Field(min_length=1, max_length=200)

    name_en: Optional[str] = None
    name_fr: Optional[str] = None
    space_type: Optional[str] = None

    floor_number: Optional[int] = None
    area: Optional[Decimal] = None


class SpaceResponse(SpaceCreate):
    id: UUID

    model_config = ConfigDict(from_attributes=True)
  
