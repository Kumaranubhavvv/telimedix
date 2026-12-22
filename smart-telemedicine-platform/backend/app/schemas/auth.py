
from typing import Literal
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    SecretStr,
    model_validator,
)


# ==========================================
# 1. LOGIN SCHEMAS
# ==========================================

class LoginRequest(BaseModel):

    email: EmailStr

    password: SecretStr = Field(
        min_length=8,
        max_length=128,
    )


class LoginResponse(BaseModel):

    message: str

    access_token: str

    token_type: Literal["bearer"] = "bearer"


# ==========================================
# 2. FORGOT PASSWORD SCHEMAS
# ==========================================

class ForgotPasswordRequest(BaseModel):

    email: EmailStr


class ForgotPasswordResponse(BaseModel):

    message: str


# ==========================================
# 3. RESET PASSWORD USING OTP
# ==========================================

class ResetPasswordOTPRequest(BaseModel):

    email: EmailStr

    otp: str = Field(
        min_length=6,
        max_length=6,
        pattern=r"^\d{6}$"
    )

    new_password: SecretStr = Field(
        min_length=8,
        max_length=128
    )

    confirm_password: SecretStr = Field(
        min_length=8,
        max_length=128
    )

    @model_validator(mode="after")
    def check_passwords(self):

        if (
            self.new_password.get_secret_value()
            != self.confirm_password.get_secret_value()
        ):
            raise ValueError("Passwords do not match")

        return self


# ==========================================
# 4. RESET PASSWORD USING TOKEN
# ==========================================

class ResetPasswordRequest(BaseModel):

    token: str = Field(
        min_length=1,
        max_length=512
    )

    new_password: SecretStr = Field(
        min_length=8,
        max_length=128
    )

    confirm_password: SecretStr = Field(
        min_length=8,
        max_length=128
    )

    @model_validator(mode="after")
    def check_passwords(self):

        if (
            self.new_password.get_secret_value()
            != self.confirm_password.get_secret_value()
        ):
            raise ValueError("Passwords do not match")

        return self


class ResetPasswordResponse(BaseModel):

    message: str


# ==========================================
# 5. REFRESH TOKEN SCHEMAS
# ==========================================

class RefreshTokenResponse(BaseModel):

    access_token: str

    token_type: Literal["bearer"] = "bearer"


# ==========================================
# 6. LOGOUT SCHEMAS
# ==========================================

class LogoutResponse(BaseModel):

    message: str


# ==========================================
# 7. CURRENT USER RESPONSE
# ==========================================

class CurrentUserResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: UUID

    full_name: str

    email: EmailStr

    role: Literal["patient", "doctor", "admin"]

    is_active: bool

    is_verified: bool
