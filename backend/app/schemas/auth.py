from uuid import UUID
from pydantic import BaseModel, ConfigDict, EmailStr, Field

class RegisterRequest(BaseModel):
    organization_code: str = Field(min_length=2, max_length=50)
    organization_name_ar: str = Field(min_length=2, max_length=200)
    organization_name_en: str | None = None
    organization_type: str = "facility_owner"
    full_name_ar: str = Field(min_length=2, max_length=200)
    email: EmailStr
    password: str = Field(min_length=10, max_length=128)

class LoginRequest(BaseModel):
    organization_code: str = Field(min_length=2, max_length=50)
    username: EmailStr
    password: str

class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    organization_id: UUID
    full_name_ar: str
    full_name_en: str | None = None
    email: EmailStr
    role: str
    preferred_language: str
    is_active: bool

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserResponse
