from fastapi import APIRouter, HTTPException, status, Depends
from typing import Optional
from app.schemas import (
    LoginRequest, LoginResponse, ForgotPasswordRequest,
    ResetPasswordRequest, ResetPasswordResponse, UserResponse
)
from app.services.auth_service import AuthService
from app.dependencies import get_current_user, get_optional_current_user
from app.utils.exceptions import AuthException, UnauthorizedException, ValidationException

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/login", response_model=LoginResponse, status_code=200)
async def login(request: LoginRequest):
    """
    Authenticate with email and password.
    
    Args:
        request: Login credentials
        
    Returns:
        Access token and user details
        
    Raises:
        401: Invalid credentials
        422: Validation error
    """
    try:
        result = await AuthService.authenticate_user(request.email, request.password)
        return result
    except AuthException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except UnauthorizedException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/logout", status_code=204)
async def logout(current_user: dict = Depends(get_current_user)):
    """
    Invalidate the current session token.
    
    Returns:
        204 No Content
    """
    try:
        await AuthService.logout_user(current_user["user_id"])
        return None
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/forgot-password", status_code=202)
async def forgot_password(request: ForgotPasswordRequest):
    """
    Request a password reset email.
    
    Args:
        request: Email for reset
        
    Returns:
        202 Accepted (always returns success for security)
    """
    try:
        await AuthService.request_password_reset(request.email)
        return {"message": "If an account with this email exists, a reset email has been sent"}
    except Exception as e:
        # Don't expose whether email exists for security
        return {"message": "If an account with this email exists, a reset email has been sent"}


@router.post("/reset-password", response_model=ResetPasswordResponse, status_code=200)
async def reset_password(request: ResetPasswordRequest):
    """
    Set a new password via a reset token.
    
    Args:
        request: Reset token and new password
        
    Returns:
        Success response
        
    Raises:
        400: Invalid or expired token
    """
    try:
        success = await AuthService.reset_password(request.token, request.newPassword)
        return {"success": success}
    except ValidationException as e:
        raise HTTPException(status_code=400, detail=e.message)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/me", response_model=UserResponse, status_code=200)
async def get_current_user_info(current_user: dict = Depends(get_current_user)):
    """
    Fetch the currently authenticated user.
    
    Returns:
        Current user details
        
    Raises:
        401: Unauthorized
    """
    try:
        user = await AuthService.get_current_user(current_user["user_id"])
        return user
    except UnauthorizedException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
