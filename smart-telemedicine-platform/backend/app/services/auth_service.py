
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.auth import LoginRequest, LoginResponse
from app.core.security import verify_password, create_access_token


def login_user(
    db: Session,
    login_data: LoginRequest,
) -> LoginResponse:

    # 1. Get email and password from request
    email = str(login_data.email)
    password = login_data.password.get_secret_value()

    # 2. Find user in database
    user = db.query(User).filter(
        User.email == email
    ).first()

    # 3. Check user existence and password
    if user is None or not verify_password(
        password,
        user.hashed_password
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    # 4. Check whether account is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Your account is inactive",
        )

    # 5. Generate JWT access token
    access_token = create_access_token(
        subject=str(user.id),
        roles=[user.role],
    )

    # 6. Return login response
    return LoginResponse(
        message="Login successful",
        access_token=access_token,
        token_type="bearer",
    )
