from pydantic import BaseModel, ConfigDict, EmailStr, Field
from uuid import UUID
from typing import Literal

ALLOWED_ROLES = {"admin", "manager", "engineer", "technician", "staff", "viewer"}

class UserCreate(BaseModel):
    full_name_ar: str = Field(min_length=2, max_length=200)
    full_name_en: str | None = Field(default=None, max_length=200)
    email: EmailStr
    password: str = Field(min_length=10, max_length=128)
    phone: str | None = Field(default=None, max_length=30)
    role: str = "staff"
    preferred_language: Literal["ar", "en", "fr"] = "ar"

class UserUpdate(BaseModel):
    full_name_ar: str | None = Field(default=None, min_length=2, max_length=200)
    full_name_en: str | None = Field(default=None, max_length=200)
    email: EmailStr | None = None
    password: str | None = Field(default=None, min_length=10, max_length=128)
    phone: str | None = Field(default=None, max_length=30)
    role: str | None = None
    preferred_language: Literal["ar", "en", "fr"] | None = None
    is_active: bool | None = None

class UserAdminResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    organization_id: UUID
    full_name_ar: str
    full_name_en: str | None = None
    email: EmailStr
    phone: str | None = None
    role: str
    preferred_language: str
    is_active: bool
