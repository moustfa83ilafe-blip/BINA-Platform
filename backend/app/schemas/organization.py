from uuid import UUID
from pydantic import BaseModel, ConfigDict, EmailStr, Field

class OrganizationCreate(BaseModel):
    code: str = Field(min_length=2, max_length=50)
    name_ar: str = Field(min_length=2, max_length=200)
    name_en: str | None = None
    name_fr: str | None = None
    organization_type: str = Field(min_length=2, max_length=50)
    email: EmailStr | None = None
    phone: str | None = None
    country: str | None = None

class OrganizationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    code: str
    name_ar: str
    name_en: str | None = None
    name_fr: str | None = None
    organization_type: str
    email: str | None = None
    phone: str | None = None
    country: str | None = None
    is_active: bool
