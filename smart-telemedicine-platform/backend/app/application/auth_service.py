
import hashlib
import secrets
from datetime import datetime, timedelta, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.repositories.auth_repository import AuthRepository
from app.security.password_hasher import hash_password, verify_password
from app.security.jwt_handler import (
    create_access_token,
    create_refresh_token,
)


class AuthService:

    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.auth_repository = AuthRepository(db)

    # --------------------------------
    # LOGIN
    # --------------------------------
    async def login(
        self,
        email: str,
        password: str,
    ) -> dict:

        # 1. Find user by email
        user = await self.auth_repository.get_user_by_email(email)

        if user is None:
            raise ValueError("Invalid email or password")

        # 2. Check account status
        if not user.is_active:
            raise ValueError("Invalid email or password")

        # 3. Verify password
        if not verify_password(
            password,
            user.hashed_password,
        ):
            raise ValueError("Invalid email or password")

        # 4. Generate JWT access token with user role
        access_token = create_access_token(
            user_id=user.id,
            roles=[user.role],
        )

        # 5. Generate refresh token
        refresh_token = create_refresh_token(user.id)

        # 6. Hash refresh token before database storage
        token_hash = hashlib.sha256(
            refresh_token.encode("utf-8")
        ).hexdigest()

        # 7. Calculate refresh token expiry
        expires_at = datetime.now(timezone.utc) + timedelta(
            days=settings.REFRESH_TOKEN_EXPIRE_DAYS
        )

        try:
            # 8. Save refresh session
            await self.auth_repository.create_refresh_session(
                user_id=user.id,
                token_hash=token_hash,
                expires_at=expires_at,
            )

            # 9. Commit transaction
            await self.db.commit()

        except Exception:
            await self.db.rollback()
            raise

        # 10. Return login data
        return {
            "message": "Login successful",
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "user": user,
        }

    # --------------------------------
    # FORGOT PASSWORD
    # --------------------------------
    async def forgot_password(self, email: str) -> dict:

        user = await self.auth_repository.get_user_by_email(email)

        message = (
            "If the email is registered, "
            "a password reset code will be sent."
        )

        if user is None:
            return {"message": message}

        # Generate six-digit OTP
        otp = f"{secrets.randbelow(1_000_000):06d}"

        token_hash = hashlib.sha256(
            otp.encode("utf-8")
        ).hexdigest()

        expires_at = datetime.now(timezone.utc) + timedelta(
            minutes=settings.PASSWORD_RESET_EXPIRE_MINUTES
        )

        try:
            from app.email.email_sender import send_password_reset_email

            # Invalidate previous reset tokens
            await self.auth_repository.invalidate_reset_tokens(user.id)

            # Store new reset token
            await self.auth_repository.create_reset_token(
                user.id,
                token_hash,
                expires_at,
            )

            # Send reset email
            send_password_reset_email(user.email, otp)

            await self.db.commit()

        except Exception:
            await self.db.rollback()
            raise

        return {"message": message}

    # --------------------------------
    # RESET PASSWORD
    # --------------------------------
    async def reset_password(
        self,
        email: str,
        otp: str,
        new_password: str,
    ) -> dict:

        # Hash received OTP
        token_hash = hashlib.sha256(
            otp.encode("utf-8")
        ).hexdigest()

        # Find user
        user = await self.auth_repository.get_user_by_email(email)

        if user is None:
            raise ValueError("Invalid or already used password reset code")

        # Find reset token
        record = await self.auth_repository.get_user_reset_token(
            user.id,
            token_hash,
        )

        if record is None or record.is_used:
            raise ValueError("Invalid or already used password reset code")

        # Check expiry
        expires_at = record.expires_at

        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)

        if expires_at <= datetime.now(timezone.utc):
            raise ValueError("Password reset code has expired")

        try:
            # Hash new password
            user.hashed_password = hash_password(new_password)

            # Mark OTP as used
            record.is_used = True

            # Revoke all existing refresh sessions
            await self.auth_repository.revoke_all_user_sessions(user.id)

            # Save changes
            await self.db.commit()

        except Exception:
            await self.db.rollback()
            raise

        return {
            "message": "Password reset successfully"
        }
