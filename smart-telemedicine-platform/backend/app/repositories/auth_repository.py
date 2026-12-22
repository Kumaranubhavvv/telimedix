
import uuid
from datetime import datetime, timezone

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.models.refresh_session import PasswordResetToken, RefreshSession


class AuthRepository:

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    # --------------------------------
    # PASSWORD RESET TOKEN
    # --------------------------------

    async def create_reset_token(
        self,
        user_id: uuid.UUID,
        token_hash: str,
        expires_at: datetime,
    ) -> PasswordResetToken:

        record = PasswordResetToken(
            user_id=user_id,
            token_hash=token_hash,
            expires_at=expires_at,
        )

        self.db.add(record)
        await self.db.flush()

        return record

    async def get_reset_token(
        self,
        token_hash: str,
    ) -> PasswordResetToken | None:

        result = await self.db.execute(
            select(PasswordResetToken).where(
                PasswordResetToken.token_hash == token_hash
            )
        )

        return result.scalar_one_or_none()

    async def get_user_reset_token(
        self,
        user_id: uuid.UUID,
        token_hash: str,
    ) -> PasswordResetToken | None:

        result = await self.db.execute(
            select(PasswordResetToken).where(
                PasswordResetToken.user_id == user_id,
                PasswordResetToken.token_hash == token_hash,
            )
        )

        return result.scalar_one_or_none()

    async def invalidate_reset_tokens(
        self,
        user_id: uuid.UUID,
    ) -> None:

        stmt = (
            update(PasswordResetToken)
            .where(
                PasswordResetToken.user_id == user_id,
                PasswordResetToken.is_used.is_(False),
            )
            .values(is_used=True)
        )

        await self.db.execute(stmt)
        await self.db.flush()

    # --------------------------------
    # USER QUERIES
    # --------------------------------

    async def get_user_by_email(
        self,
        email: str,
    ) -> User | None:

        stmt = select(User).where(
            User.email == email.strip().lower()
        )

        result = await self.db.execute(stmt)

        return result.scalar_one_or_none()

    async def get_user_by_id(
        self,
        user_id: uuid.UUID,
    ) -> User | None:

        result = await self.db.execute(
            select(User).where(User.id == user_id)
        )

        return result.scalar_one_or_none()

    # --------------------------------
    # REFRESH SESSION
    # --------------------------------

    async def create_refresh_session(
        self,
        user_id: uuid.UUID,
        token_hash: str,
        expires_at: datetime,
    ) -> RefreshSession:

        refresh_session = RefreshSession(
            user_id=user_id,
            token_hash=token_hash,
            expires_at=expires_at,
        )

        self.db.add(refresh_session)
        await self.db.flush()

        return refresh_session

    async def get_refresh_session_by_hash(
        self,
        token_hash: str,
    ) -> RefreshSession | None:

        stmt = select(RefreshSession).where(
            RefreshSession.token_hash == token_hash
        )

        result = await self.db.execute(stmt)

        return result.scalar_one_or_none()

    async def revoke_refresh_session(
        self,
        session: RefreshSession,
    ) -> None:

        if session.revoked_at is None:
            session.revoked_at = datetime.now(timezone.utc)
            await self.db.flush()

    async def revoke_all_user_sessions(
        self,
        user_id: uuid.UUID,
    ) -> None:

        now = datetime.now(timezone.utc)

        stmt = (
            update(RefreshSession)
            .where(
                RefreshSession.user_id == user_id,
                RefreshSession.revoked_at.is_(None),
            )
            .values(revoked_at=now)
            .execution_options(
                synchronize_session="fetch"
            )
        )

        await self.db.execute(stmt)
        await self.db.flush()
