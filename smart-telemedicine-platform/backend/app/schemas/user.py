# app/schemas/user.py
from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field


# 1. Role Schema: User ke roles (jaise PATIENT, DOCTOR, ADMIN) dikhane ke liye
class RoleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: Optional[str] = None


# 2. User Create Schema: Naya user register karte waqt incoming payload validate karne ke liye
class UserCreateRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


# 3. User Update Schema: Profile ya account status update ke liye optional fields
class UserUpdateRequest(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=120)
    is_active: Optional[bool] = None


# 4. User Response Schema: Safe user data return karne ke liye (hashed_password bilkul nahi)
class UserResponse(BaseModel):
    # from_attributes=True se SQLAlchemy ORM object se directly fields read ho jaate hain
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    full_name: str
    email: EmailStr
    is_active: bool
    is_verified: bool
    created_at: Optional[datetime] = None
    roles: list[RoleResponse] = []