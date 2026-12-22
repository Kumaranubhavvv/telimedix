
from uuid import UUID
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User


class UserRepository:

    def __init__(self, db: AsyncSession):
        self.db = db

    # Find user by email
    async def get_by_email(
        self,
        email: str,
    ) -> Optional[User]:

        stmt = select(User).where(User.email == email)

        result = await self.db.execute(stmt)

        return result.scalar_one_or_none()

    # Find user by UUID
    async def get_by_id(
        self,
        user_id: UUID,
    ) -> Optional[User]:

        stmt = select(User).where(User.id == user_id)

        result = await self.db.execute(stmt)

        return result.scalar_one_or_none()

    # Check whether email already exists
    async def email_exists(
        self,
        email: str,
    ) -> bool:

        stmt = select(User.id).where(User.email == email)

        result = await self.db.execute(stmt)

        return result.scalar_one_or_none() is not None

    # Create a new user
    async def create(
        self,
        full_name: str,
        email: str,
        hashed_password: str,
    ) -> User:

        user = User(
            full_name=full_name,
            email=email,
            hashed_password=hashed_password,
        )

        self.db.add(user)

        await self.db.flush()

        return user


# Helper function for authentication dependencies
async def get_user_by_id(
    db: AsyncSession,
    user_id: UUID,
) -> Optional[User]:

    repository = UserRepository(db)

    return await repository.get_by_id(user_id)
