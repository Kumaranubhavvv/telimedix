
import hashlib
from datetime import datetime, timedelta, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.repositories.user_repository import UserRepository
from app.repositories.password_reset_repository import (
    PasswordResetTokenRepository,
)
from app.security.token_generator import generate_reset_token
from app.email.email_sender import send_password_reset_email


def hash_reset_token(token: str) -> str:
    """
    Hash the original reset token using SHA-256.
    Only the hash is stored in the database.
    """
    return hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()


async def forgot_password(
    db: AsyncSession,
    email: str,
) -> dict:

    # STEP 1: Create user repository
    user_repository = UserRepository(db)

    # STEP 2: Find user using email
    user = await user_repository.get_by_email(email)

    # STEP 3: Return a generic response
    success_message = (
        "If the email is registered, "
        "a password reset link will be sent."
    )

    if user is None:
        return {"message": success_message}

    # STEP 4: Generate reset token
    reset_token = generate_reset_token()

    # STEP 5: Hash reset token
    hashed_token = hash_reset_token(reset_token)

    # STEP 6: Calculate expiry time
    expires_at = datetime.now(timezone.utc) + timedelta(
        minutes=settings.PASSWORD_RESET_EXPIRE_MINUTES
    )

    # STEP 7: Create reset-token repository
    reset_repository = PasswordResetTokenRepository(db)

    # STEP 8: Invalidate previous active tokens
    await reset_repository.invalidate_active_tokens(user.id)

    # STEP 9: Save new token hash in database
    await reset_repository.create_token(
        user_id=user.id,
        token_hash=hashed_token,
        expires_at=expires_at,
    )

    # STEP 10: Create reset password link
    reset_link = (
        f"{settings.FRONTEND_RESET_PASSWORD_URL}"
        f"?token={reset_token}"
    )

    # STEP 11: Send reset email
    try:
        send_password_reset_email(
            recipient_email=user.email,
            reset_link=reset_link,
        )

    except Exception as error:
        await reset_repository.invalidate_active_tokens(user.id)

        raise RuntimeError(
            "Unable to send password reset email. Please try again."
        ) from error

    # STEP 12: Return response
    return {
        "message": success_message
    }
