
import hashlib
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.repositories.user_repository import UserRepository
from app.repositories.password_reset_repository import (
    PasswordResetTokenRepository,
)
from app.security.password_hasher import hash_password


def reset_password(
    db: Session,
    token: str,
    new_password: str,
) -> dict:

    # 1. Convert the received token into a hash
    token_hash = hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()

    # 2. Create password reset repository
    reset_repository = PasswordResetTokenRepository(db)

    # 3. Find the token in the database
    reset_record = reset_repository.get_by_token_hash(token_hash)

    # 4. Check whether token exists
    if reset_record is None:
        raise ValueError("Invalid password reset token")

    # 5. Check whether token is already used
    if reset_record.is_used:
        raise ValueError("This reset link has already been used")

    # 6. Check whether token has expired
    current_time = datetime.now(timezone.utc)

    if reset_record.expires_at <= current_time:
        raise ValueError("Password reset link has expired")

    # 7. Find the user using user_id
    user_repository = UserRepository(db)

    user = user_repository.get_by_id(reset_record.user_id)

    if user is None:
        raise ValueError("User not found")

    # 8. Hash the new password using Argon2
    hashed_password = hash_password(new_password)

    # 9. Update the password in the database
    user_repository.update_password(
        user=user,
        new_hashed_password=hashed_password
    )

    # 10. Mark reset token as used
    reset_repository.mark_token_as_used(reset_record)

    # 11. Return success message
    return {
        "message": "Password reset successfully"
    }
