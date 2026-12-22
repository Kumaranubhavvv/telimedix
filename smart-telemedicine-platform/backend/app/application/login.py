
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.user_repository import UserRepository
from app.security.password_hasher import verify_password
from app.security.jwt_handler import (
    create_access_token,
    create_refresh_token,
)


async def login_user(
    db: AsyncSession,
    email: str,
    entered_password: str,
):
    # Step 1: Create repository object
    user_repository = UserRepository(db)

    # Step 2: Find user by email
    user = await user_repository.get_by_email(email)

    # Step 3: Check if user exists
    if user is None:
        raise ValueError("Invalid email or password")

    # Step 4: Check if account is active
    if not user.is_active:
        raise ValueError("Account is inactive")

    # Step 5: Verify password
    is_valid = verify_password(
        entered_password,
        user.hashed_password,
    )

    if not is_valid:
        raise ValueError("Invalid email or password")

    # Step 6: Generate JWT tokens
    access_token = create_access_token(user.id)
    refresh_token = create_refresh_token(user.id)

    # Step 7: Return login result
    return {
        "message": "Login successful",
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
    }
