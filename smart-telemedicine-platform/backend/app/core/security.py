
# app/core/security.py

from datetime import datetime, timedelta, timezone
from typing import Any
import hashlib
import secrets

import jwt
from pwdlib import PasswordHash

from app.core.config import settings


# --------------------------------
# PASSWORD HASHING
# --------------------------------

password_hasher = PasswordHash.recommended()


def hash_password(plain_password: str) -> str:
    """Hash a password using the recommended Argon2 algorithm."""
    return password_hasher.hash(plain_password)


def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:
    """Verify a plain password against its stored hash."""
    return password_hasher.verify(
        plain_password,
        hashed_password
    )


# --------------------------------
# REFRESH TOKEN
# --------------------------------

def generate_refresh_token() -> str:
    """Generate a cryptographically secure random refresh token."""
    return secrets.token_urlsafe(64)


def hash_token(raw_token: str) -> str:
    """Hash a refresh token before storing it in the database."""
    return hashlib.sha256(
        raw_token.encode("utf-8")
    ).hexdigest()


# --------------------------------
# JWT SECRET
# --------------------------------

def get_access_token_secret() -> str:
    """Return the configured access-token signing secret."""

    secret = (
        settings.ACCESS_TOKEN_SECRET_KEY
        or settings.JWT_SECRET_KEY
        or settings.SECRET_KEY
    )

    if not secret:
        raise ValueError("JWT access token secret is not configured.")

    return secret


# --------------------------------
# CREATE ACCESS TOKEN
# --------------------------------

def create_access_token(
    subject: str,
    roles: list[str],
    expires_minutes: int | None = None
) -> str:
    """Create a signed JWT access token."""

    if not subject or not subject.strip():
        raise ValueError("Token subject cannot be empty.")

    expiry = (
        expires_minutes
        if expires_minutes is not None
        else settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )

    if expiry <= 0:
        raise ValueError("Token expiry must be greater than zero.")

    now = datetime.now(timezone.utc)

    payload: dict[str, Any] = {
        "sub": subject,
        "roles": roles,
        "iss": "stvcp-api",
        "aud": "stvcp-web",
        "iat": now,
        "exp": now + timedelta(minutes=expiry),
        "jti": secrets.token_hex(16)
    }

    token = jwt.encode(
        payload,
        get_access_token_secret(),
        algorithm=settings.JWT_ALGORITHM
    )

    return token


# --------------------------------
# VERIFY ACCESS TOKEN
# --------------------------------

def decode_access_token(token: str) -> dict[str, Any]:
    """Decode and validate a JWT access token."""

    payload = jwt.decode(
        token,
        get_access_token_secret(),
        algorithms=[settings.JWT_ALGORITHM],
        audience="stvcp-web",
        issuer="stvcp-api",
        options={
            "require": [
                "exp",
                "iat",
                "sub",
                "jti",
                "iss",
                "aud"
            ]
        }
    )

    return payload
