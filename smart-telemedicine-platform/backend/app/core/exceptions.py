# app/core/exceptions.py
from typing import Any, Optional


class AppError(Exception):
    """Base exception for all STVCP domain & application errors."""

    def __init__(
        self,
        message: str = "An unexpected application error occurred.",
        status_code: int = 400,
        error_code: str = "APP_ERROR",
        details: Optional[Any] = None,
    ) -> None:
        self.message = message
        self.status_code = status_code
        self.error_code = error_code
        self.details = details
        super().__init__(self.message)


# ==========================================
# AUTHENTICATION & AUTHORIZATION ERRORS
# ==========================================

class InvalidCredentialsError(AppError):
    """Raised when email does not exist or Argon2id password verification fails."""

    def __init__(self, message: str = "Invalid email or password.") -> None:
        super().__init__(
            message=message,
            status_code=401,
            error_code="INVALID_CREDENTIALS",
        )


class InactiveUserError(AppError):
    """Raised when a user account is disabled or inactive."""

    def __init__(self, message: str = "User account is inactive.") -> None:
        super().__init__(
            message=message,
            status_code=403,
            error_code="INACTIVE_USER",
        )


class PermissionDeniedError(AppError):
    """Raised when user lacks required RBAC role or permission."""

    def __init__(self, message: str = "You do not have permission to perform this action.") -> None:
        super().__init__(
            message=message,
            status_code=403,
            error_code="PERMISSION_DENIED",
        )


class InvalidTokenError(AppError):
    """Raised when JWT or reset/refresh token is malformed, expired, or invalid."""

    def __init__(self, message: str = "Invalid or expired token.") -> None:
        super().__init__(
            message=message,
            status_code=401,
            error_code="INVALID_TOKEN",
        )


class SessionRevokedError(AppError):
    """Raised when a refresh token is already revoked, expired, or reuse is detected."""

    def __init__(self, message: str = "Refresh session is invalid or revoked.") -> None:
        super().__init__(
            message=message,
            status_code=401,
            error_code="SESSION_REVOKED",
        )


class RateLimitExceededError(AppError):
    """Raised when Redis rate limiter blocks excessive failed attempts."""

    def __init__(
        self,
        message: str = "Too many failed attempts. Please try again later.",
        retry_after: Optional[int] = None,
    ) -> None:
        super().__init__(
            message=message,
            status_code=429,
            error_code="RATE_LIMIT_EXCEEDED",
            details={"retry_after": retry_after} if retry_after is not None else None,
        )