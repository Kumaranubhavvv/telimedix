
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.database.session import get_db
from app.application.auth_service import AuthService
from app.schemas.auth import (
    ForgotPasswordRequest,
    LoginRequest,
    LoginResponse,
    ResetPasswordOTPRequest,
    ResetPasswordResponse,
)
from app.core.config import settings


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


# ==========================================
# 1. LOGIN
# ==========================================

@router.post(
    "/login",
    response_model=LoginResponse,
    status_code=status.HTTP_200_OK,
)
async def login(
    request: LoginRequest,
    response: Response,
    db: AsyncSession = Depends(get_db),
):

    auth_service = AuthService(db)

    try:
        result = await auth_service.login(
            email=str(request.email),
            password=request.password.get_secret_value(),
        )

        # Set refresh token in HttpOnly cookie
        response.set_cookie(
            key="refresh_token",
            value=result["refresh_token"],
            httponly=True,
            secure=settings.COOKIE_SECURE,
            samesite=settings.COOKIE_SAMESITE,
            max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60,
            path=settings.COOKIE_PATH,
        )

        # Never expose refresh token in JSON response
        return {
            "message": result["message"],
            "access_token": result["access_token"],
            "token_type": result["token_type"],
        }

    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )


@router.post("/forgot-password", response_model=ResetPasswordResponse)
async def forgot_password(request: ForgotPasswordRequest, db: AsyncSession = Depends(get_db)):
    try:
        return await AuthService(db).forgot_password(str(request.email))
    except Exception as error:
        raise HTTPException(status_code=503, detail="Unable to send password reset code") from error


@router.post("/reset-password", response_model=ResetPasswordResponse)
async def reset_password(request: ResetPasswordOTPRequest, db: AsyncSession = Depends(get_db)):
    try:
        return await AuthService(db).reset_password(
            email=str(request.email),
            otp=request.otp,
            new_password=request.new_password.get_secret_value(),
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

