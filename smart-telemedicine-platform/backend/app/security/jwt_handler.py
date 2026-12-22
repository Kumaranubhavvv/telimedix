
from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4
from typing import Any

import jwt
from jwt.exceptions import InvalidTokenError

from app.core.config import settings


ISSUER = "stvcp-api"
AUDIENCE = "stvcp-web"


def _access_secret_key() -> str:
    secret = (
        settings.ACCESS_TOKEN_SECRET_KEY
        or settings.JWT_SECRET_KEY
        or settings.SECRET_KEY
    )

    if not secret or not secret.strip():
        raise RuntimeError("Access JWT secret is not configured")

    return secret


def _refresh_secret_key() -> str:
    secret = (
        settings.REFRESH_TOKEN_SECRET_KEY
        or settings.JWT_SECRET_KEY
        or settings.SECRET_KEY
    )

    if not secret or not secret.strip():
        raise RuntimeError("Refresh JWT secret is not configured")

    return secret


def _validate_expiry() -> None:
    if settings.ACCESS_TOKEN_EXPIRE_MINUTES <= 0:
        raise ValueError("Access token expiry must be positive")

    if settings.REFRESH_TOKEN_EXPIRE_DAYS <= 0:
        raise ValueError("Refresh token expiry must be positive")


# ==========================================
# 1. CREATE ACCESS TOKEN
# ==========================================

def create_access_token(
    user_id: UUID,
    roles: list[str],
) -> str:

    _validate_expiry()

    now = datetime.now(timezone.utc)

    payload = {
        "sub": str(user_id),
        "roles": roles,
        "type": "access",
        "iss": ISSUER,
        "aud": AUDIENCE,
        "jti": str(uuid4()),
        "iat": now,
        "exp": now + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        ),
    }

    return jwt.encode(
        payload,
        _access_secret_key(),
        algorithm=settings.JWT_ALGORITHM,
    )


# ==========================================
# 2. CREATE REFRESH TOKEN
# ==========================================

def create_refresh_token(user_id: UUID) -> str:

    _validate_expiry()

    now = datetime.now(timezone.utc)

    payload = {
        "sub": str(user_id),
        "type": "refresh",
        "iss": ISSUER,
        "aud": AUDIENCE,
        "jti": str(uuid4()),
        "iat": now,
        "exp": now + timedelta(
            days=settings.REFRESH_TOKEN_EXPIRE_DAYS
        ),
    }

    return jwt.encode(
        payload,
        _refresh_secret_key(),
        algorithm=settings.JWT_ALGORITHM,
    )


# ==========================================
# 3. DECODE AND VERIFY TOKEN
# ==========================================

def decode_token(
    token: str,
    expected_type: str,
) -> dict[str, Any]:

    if expected_type not in {"access", "refresh"}:
        raise ValueError("Invalid expected token type")

    secret_key = (
        _access_secret_key()
        if expected_type == "access"
        else _refresh_secret_key()
    )

    try:
        payload = jwt.decode(
            token,
            secret_key,
            algorithms=[settings.JWT_ALGORITHM],
            issuer=ISSUER,
            audience=AUDIENCE,
            options={
                "require": [
                    "sub",
                    "exp",
                    "iat",
                    "jti",
                    "type",
                    "iss",
                    "aud",
                ],
            },
        )

        if payload["type"] != expected_type:
            raise ValueError("Invalid token type")

        UUID(payload["sub"])
        UUID(payload["jti"])

        if expected_type == "access":
            roles = payload.get("roles")

            if (
                not isinstance(roles, list)
                or not roles
                or not all(
                    isinstance(role, str)
                    and role in {"patient", "doctor", "admin"}
                    for role in roles
                )
            ):
                raise ValueError("Invalid token roles")

        return payload

    except InvalidTokenError as exc:
        raise ValueError("Invalid or expired token") from exc

    except (ValueError, TypeError, KeyError) as exc:
        raise ValueError("Invalid token payload") from exc


# ==========================================
# 4. DECODE ACCESS TOKEN
# ==========================================

def decode_access_token(token: str) -> dict[str, Any]:
    return decode_token(token, expected_type="access")


# ==========================================
# 5. DECODE REFRESH TOKEN
# ==========================================

def decode_refresh_token(token: str) -> dict[str, Any]:
    return decode_token(token, expected_type="refresh")
