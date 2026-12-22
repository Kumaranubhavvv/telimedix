
import hashlib
from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy.orm import Session

from app.repositories.user_repository import UserRepository
from app.repositories.refresh_token_repository import (
    RefreshTokenRepository,
)
from app.security.jwt_handler import (
    decode_token,
    create_access_token,
    create_refresh_token,
)


def hash_refresh_token(token: str) -> str:
    """Hash the refresh token before database storage."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def refresh_tokens(db: Session, refresh_token: str) -> dict:
    try:
        # 1. Validate the refresh JWT and its expiry
        payload = decode_token(
            refresh_token,
            expected_type="refresh"
        )

        # 2. Get user ID from the JWT
        user_id = UUID(payload["sub"])

        # 3. Hash the received refresh token
        old_token_hash = hash_refresh_token(refresh_token)

        # 4. Find the token in the database
        token_repository = RefreshTokenRepository(db)

        stored_token = token_repository.get_by_hash(old_token_hash)

        if stored_token is None or stored_token.revoked:
            raise ValueError("Invalid or revoked refresh token")

        # 5. Find the user
        user_repository = UserRepository(db)
        user = user_repository.get_by_id(user_id)

        if user is None or not user.is_active:
            raise ValueError("User account is unavailable")

        # 6. Revoke the old refresh token
        token_repository.revoke_token(stored_token)

        # 7. Generate new tokens
        new_access_token = create_access_token(user.id)
        new_refresh_token = create_refresh_token(user.id)

        # 8. Hash the new refresh token
        new_token_hash = hash_refresh_token(new_refresh_token)

        # 9. Read expiry from the newly generated JWT
        new_payload = decode_token(
            new_refresh_token,
            expected_type="refresh"
        )

        expires_at = datetime.fromtimestamp(
            new_payload["exp"],
            tz=timezone.utc
        )

        # 10. Save the new refresh token hash
        token_repository.create_token(
            user_id=user.id,
            token_hash=new_token_hash,
            expires_at=expires_at
        )

        # 11. Commit rotation together
        db.commit()

        return {
            "access_token": new_access_token,
            "refresh_token": new_refresh_token,
            "token_type": "bearer"
        }

    except Exception:
        db.rollback()
        raise
