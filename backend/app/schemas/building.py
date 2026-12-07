from decimal import Decimal
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field

class BuildingCreate(BaseModel):
    organization_id: UUID
    building_code: str = Field(min_length=1, max_length=50)
    name_ar: str = Field(min_length=1, max_length=200)
    name_en: str | None = None
    name_fr: str | None = None
    building_type: str | None = None
    address: str | None = None
    city: str | None = None
    country: str | None = None
    total_area: Decimal | None = Field(default=None, ge=0)
    number_of_floors: int = Field(default=1, gt=0)
    construction_year: int | None = Field(default=None, ge=1, le=9999)

class BuildingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    organization_id: UUID
    building_code: str
    name_ar: str
    name_en: str | None = None
    name_fr: str | None = None
    building_type: str | None = None
    address: str | None = None
    city: str | None = None
    country: str | None = None
    total_area: Decimal | None = None
    number_of_floors: int
    construction_year: int | None = None
    operational_status: str
