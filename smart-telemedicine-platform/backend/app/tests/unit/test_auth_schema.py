
import pytest
from pydantic import ValidationError
from uuid import uuid4

from app.schemas.auth import (
    LoginRequest,
    ForgotPasswordRequest,
    ResetPasswordRequest,
    CurrentUserResponse,
)


def test_valid_login_request():
    data = LoginRequest(
        email="test@example.com",
        password="StrongPass123"
    )

    assert data.email == "test@example.com"
    assert data.password.get_secret_value() == "StrongPass123"


def test_invalid_login_email():
    with pytest.raises(ValidationError):
        LoginRequest(
            email="invalid-email",
            password="StrongPass123"
        )


def test_login_password_too_short():
    with pytest.raises(ValidationError):
        LoginRequest(
            email="test@example.com",
            password="123"
        )


def test_valid_forgot_password_request():
    data = ForgotPasswordRequest(email="test@example.com")

    assert data.email == "test@example.com"


def test_valid_reset_password_request():
    data = ResetPasswordRequest(
        token="valid-reset-token",
        new_password="NewPassword123",
        confirm_password="NewPassword123"
    )

    assert data.new_password.get_secret_value() == "NewPassword123"


def test_reset_password_mismatch():
    with pytest.raises(ValidationError):
        ResetPasswordRequest(
            token="valid-reset-token",
            new_password="NewPassword123",
            confirm_password="DifferentPassword123"
        )


def test_current_user_response():
    user_id = uuid4()

    data = CurrentUserResponse(
        id=user_id,
        full_name="Anubhav Kumar",
        email="test@example.com",
        is_active=True,
        is_verified=True
    )

    assert data.id == user_id
    assert data.full_name == "Anubhav Kumar"
    assert data.is_active is True
    assert data.is_verified is True
