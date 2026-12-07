from datetime import date, datetime
from decimal import Decimal
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field

class ContractCreate(BaseModel):
    contract_number: str = Field(min_length=1, max_length=80)
    title_ar: str = Field(min_length=1, max_length=250)
    title_en: str | None = Field(default=None, max_length=250)
    title_fr: str | None = Field(default=None, max_length=250)
    contractor_name: str | None = Field(default=None, max_length=200)
    start_date: date | None = None
    end_date: date | None = None
    contract_value: Decimal | None = Field(default=None, ge=0)
    contract_status: str = Field(default="active", max_length=30)

class ContractUpdate(BaseModel):
    contract_number: str | None = Field(default=None, min_length=1, max_length=80)
    title_ar: str | None = Field(default=None, min_length=1, max_length=250)
    title_en: str | None = Field(default=None, max_length=250)
    title_fr: str | None = Field(default=None, max_length=250)
    contractor_name: str | None = Field(default=None, max_length=200)
    start_date: date | None = None
    end_date: date | None = None
    contract_value: Decimal | None = Field(default=None, ge=0)
    contract_status: str | None = Field(default=None, max_length=30)

class ContractResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    contract_number: str
    title_ar: str
    title_en: str | None = None
    title_fr: str | None = None
    contractor_name: str | None = None
    start_date: date | None = None
    end_date: date | None = None
    contract_value: Decimal | None = None
    contract_status: str
    created_at: datetime
