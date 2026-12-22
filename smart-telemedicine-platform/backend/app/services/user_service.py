# app/services/auth_service.py
from datetime import datetime, timedelta, timezone
from typing import Any
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.exceptions import (
    InvalidCredentialsError,
    InactiveUserError,
    RateLimitExceededError,
    SessionRevokedError,
)
from app.core.security import (
    create_access_token,
    generate_refresh_token,
    hash_password,
    hash_token,
    verify_password,
)
from app.repositories.auth_repository import AuthRepository
from app.repositories.user_repository import UserRepository


class AuthService:
    def __init__(self, db: AsyncSession, redis_client: Any) -> None:
        # DB session aur Redis client inject karte hain taaki testing aur layering clean rahe
        self.db = db
        self.redis = redis_client
        self.users = UserRepository(db)
        self.auth_repo = AuthRepository(db)

    def _fail_key(self, email: str, client_ip: str) -> str:
        # Email aur IP dono ko combine karke rate-limit key banate hain
        return f"login_fail:{email.strip().lower()}:{client_ip}"

    async def _check_rate_limit(self, key: str) -> None:
        # Redis mein failed login count check karte hain
        attempts = await self.redis.get(key)
        if attempts is not None and int(attempts) >= settings.MAX_LOGIN_ATTEMPTS:
            raise RateLimitExceededError("Too many failed login attempts. Try again later.")

    async def _record_failed_login(self, key: str) -> None:
        # Fail hone par counter increment karte hain aur lockout TTL set karte hain
        count = await self.redis.incr(key)
        if count == 1:
            await self.redis.expire(key, settings.LOGIN_LOCKOUT_SECONDS)

    async def _clear_failed_login(self, key: str) -> None:
        # Successful login par purani failed attempts clear kar dete hain
        await self.redis.delete(key)

    async def _issue_token_pair(self, user: Any) -> tuple[str, str]:
        # User ke role names extract karke 15-min access JWT banate hain
        role_names = [r.name for r in getattr(user, "roles", [])]
        access_token = create_access_token(
            subject=str(user.id),
            roles=role_names,
            expires_minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES,
        )

        # Random refresh token banate hain; DB mein sirf SHA-256 hash save hoga
        raw_refresh = generate_refresh_token()
        token_digest = hash_token(raw_refresh)
        expires_at = datetime.now(timezone.utc) + timedelta(
            days=settings.REFRESH_TOKEN_EXPIRE_DAYS
        )

        await self.auth_repo.create_refresh_session(
            user_id=user.id,
            token_hash=token_digest,
            expires_at=expires_at,
        )
        return access_token, raw_refresh

    async def login(
        self,
        email: str,
        password: str,
        client_ip: str = "unknown",
    ) -> tuple[str, str, Any]:
        fail_key = self._fail_key(email, client_ip)
        await self._check_rate_limit(fail_key)

        user = await self.users.get_by_email(email)
        if user is None or not verify_password(password, user.hashed_password):
            # User na mile ya password galat ho toh failed attempt record karke 401-style error do
            await self._record_failed_login(fail_key)
            raise InvalidCredentialsError("Invalid email or password.")

        if not user.is_active:
            raise InactiveUserError("User account is inactive.")

        # Login successful: rate-limit counter hatao aur tokens issue karo
        await self._clear_failed_login(fail_key)
        access_token, raw_refresh = await self._issue_token_pair(user)
        await self.db.commit()
        await self.db.refresh(user)
        return access_token, raw_refresh, user

    async def rotate_refresh_token(self, raw_refresh_token: str) -> tuple[str, str]:
        token_digest = hash_token(raw_refresh_token)
        session = await self.auth_repo.get_refresh_session_by_hash(token_digest)

        if session is None:
            raise SessionRevokedError("Invalid refresh session.")

        # Token reuse detection: agar session pehle hi revoke ho chuka hai, toh sab sessions revoke karo!
        if session.revoked_at is not None:
            await self.auth_repo.revoke_all_user_sessions(session.user_id)
            await self.db.commit()
            raise SessionRevokedError("Refresh token reuse detected. All sessions revoked.")

        # Expiry check
        if session.expires_at <= datetime.now(timezone.utc):
            await self.auth_repo.revoke_refresh_session(session)
            await self.db.commit()
            raise SessionRevokedError("Refresh session expired.")

        user = await self.users.get_by_id(session.user_id)
        if user is None or not user.is_active:
            await self.auth_repo.revoke_all_user_sessions(session.user_id)
            await self.db.commit()
            raise SessionRevokedError("User inactive or not found.")

        # Purana session revoke karo aur naya token pair issue karo
        await self.auth_repo.revoke_refresh_session(session)
        new_access, new_refresh = await self._issue_token_pair(user)
        await self.db.commit()
        return new_access, new_refresh

    async def logout(self, raw_refresh_token: str | None) -> None:
        if not raw_refresh_token:
            return
        token_digest = hash_token(raw_refresh_token)
        session = await self.auth_repo.get_refresh_session_by_hash(token_digest)
        if session is not None:
            await self.auth_repo.revoke_refresh_session(session)
            await self.db.commit()