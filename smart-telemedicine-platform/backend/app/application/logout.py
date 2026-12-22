
import hashlib

from sqlalchemy.orm import Session

from app.repositories.refresh_token_repository import (
    RefreshTokenRepository,
)
from app.security.jwt_handler import decode_token


def hash_refresh_token(token: str) -> str:
    """
    Convert the refresh token into SHA-256 hash.
    The database stores only the hash.
    """
    return hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()


def logout_user(db: Session, refresh_token: str) -> dict:

    try:
        # STEP 1: Validate the refresh token
        payload = decode_token(
            refresh_token,
            expected_type="refresh"
        )

        # STEP 2: Convert the original token into a hash
        token_hash = hash_refresh_token(refresh_token)

        # STEP 3: Create repository object
        token_repository = RefreshTokenRepository(db)

        # STEP 4: Find the token in the database
        stored_token = token_repository.get_by_hash(token_hash)

        # STEP 5: Check whether token exists
        if stored_token is None:
            raise ValueError("Invalid refresh token")

        # STEP 6: Check whether token is already revoked
        if stored_token.revoked:
            raise ValueError("Refresh token already revoked")

        # STEP 7: Revoke the refresh token
        token_repository.revoke_token(stored_token)

        # STEP 8: Save changes in the database
        db.commit()

        # STEP 9: Return success response
        return {
            "message": "Logout successful"
        }

    except Exception:
        db.rollback()
        raise
