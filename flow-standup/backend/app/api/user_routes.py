from fastapi import APIRouter, HTTPException, Query, Depends, UploadFile, File
from typing import Optional, List
from app.schemas import (
    UserResponse, UserCreate, UserUpdate, UserPreferencesResponse,
    UserPreferencesUpdate, AvatarUploadResponse, ChangePasswordRequest
)
from app.services.user_service import UserService
from app.services.report_service import AuditService
from app.dependencies import get_current_user, get_current_admin_user
from app.utils.exceptions import (
    NotFoundException, ConflictException, ValidationException, UnauthorizedException
)

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("", status_code=200)
async def list_users(
    search: Optional[str] = Query(None),
    role: Optional[str] = Query(None),
    isActive: Optional[bool] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(25, ge=1, le=100),
    current_user: dict = Depends(get_current_admin_user)
):
    """
    List users (Admin only).
    
    Query Parameters:
        search: Search by name or email
        role: Filter by role (developer, pm, admin)
        isActive: Filter by active status
        page: Page number
        limit: Items per page
        
    Returns:
        Paginated users
    """
    try:
        result = await UserService.list_users(search, role, isActive, page, limit)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("", response_model=UserResponse, status_code=201)
async def create_user(
    request: UserCreate,
    current_user: dict = Depends(get_current_admin_user)
):
    """
    Create a new user (Admin only).
    
    Args:
        request: User creation details
        
    Returns:
        Created user
        
    Raises:
        409: Email already in use
        422: Validation error
    """
    try:
        user = await UserService.create_user(
            request.fullName,
            request.email,
            request.password,
            [role.value for role in request.roles]
        )
        try:
            await AuditService.log_action(
                actor_user_id=current_user["user_id"],
                action="CREATE_USER",
                entity_type="user",
                entity_id=user["id"],
                metadata={"email": user.get("email")},
            )
        except Exception:
            pass
        return user
    except ConflictException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except ValidationException as e:
        raise HTTPException(status_code=e.status_code, detail={"error": e.message, "fields": e.fields})
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{userId}", response_model=UserResponse, status_code=200)
async def get_user(
    userId: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Get a user's profile.
    
    Args:
        userId: User ID
        
    Returns:
        User details
        
    Raises:
        404: User not found
    """
    try:
        user = await UserService.get_user(userId)
        return user
    except NotFoundException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.patch("/{userId}", response_model=UserResponse, status_code=200)
async def update_user(
    userId: str,
    request: UserUpdate,
    current_user: dict = Depends(get_current_admin_user)
):
    """
    Update user details (Admin only).
    
    Args:
        userId: User ID
        request: Updated user details
        
    Returns:
        Updated user
        
    Raises:
        404: User not found
    """
    try:
        user = await UserService.update_user(
            userId,
            request.fullName,
            request.email,
            [role.value for role in request.roles] if request.roles else None,
            request.isActive
        )
        try:
            await AuditService.log_action(
                actor_user_id=current_user["user_id"],
                action="UPDATE_USER",
                entity_type="user",
                entity_id=userId,
            )
        except Exception:
            pass
        return user
    except ConflictException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except NotFoundException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{userId}", status_code=204)
async def delete_user(
    userId: str,
    current_user: dict = Depends(get_current_admin_user)
):
    """
    Soft-delete user (Admin only).
    
    Args:
        userId: User ID
        
    Returns:
        204 No Content
    """
    try:
        await UserService.delete_user(userId)
        try:
            await AuditService.log_action(
                actor_user_id=current_user["user_id"],
                action="DELETE_USER",
                entity_type="user",
                entity_id=userId,
            )
        except Exception:
            pass
        return None
    except NotFoundException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.patch("/{userId}/deactivate", response_model=UserResponse, status_code=200)
async def deactivate_user(
    userId: str,
    current_user: dict = Depends(get_current_admin_user)
):
    """
    Deactivate user (Admin only).
    
    Args:
        userId: User ID
        
    Returns:
        Deactivated user
        
    Raises:
        404: User not found
    """
    try:
        user = await UserService.deactivate_user(userId)
        try:
            await AuditService.log_action(
                actor_user_id=current_user["user_id"],
                action="DEACTIVATE_USER",
                entity_type="user",
                entity_id=userId,
            )
        except Exception:
            pass
        return user
    except NotFoundException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{userId}/preferences", response_model=UserPreferencesResponse, status_code=200)
async def get_preferences(
    userId: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Get notification preferences.
    
    Args:
        userId: User ID
        
    Returns:
        User preferences
        
    Raises:
        404: User not found
    """
    try:
        prefs = await UserService.get_preferences(userId)
        return prefs
    except NotFoundException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.patch("/{userId}/preferences", response_model=UserPreferencesResponse, status_code=200)
async def update_preferences(
    userId: str,
    request: UserPreferencesUpdate,
    current_user: dict = Depends(get_current_user)
):
    """
    Update notification preferences.
    
    Args:
        userId: User ID
        request: Updated preferences
        
    Returns:
        Updated preferences
        
    Raises:
        404: User not found
    """
    try:
        prefs = await UserService.update_preferences(
            userId,
            request.emailReminders,
            request.blockerAlerts,
            request.ackNotifications
        )
        return prefs
    except NotFoundException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.patch("/{userId}/password", status_code=204)
async def change_password(
    userId: str,
    request: ChangePasswordRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    Change user's password.
    
    Args:
        userId: User ID
        current_password: Current password
        new_password: New password
        
    Returns:
        204 No Content
        
    Raises:
        401: Current password incorrect
        404: User not found
    """
    try:
        await UserService.change_password(userId, request.currentPassword, request.newPassword)
        try:
            await AuditService.log_action(
                actor_user_id=current_user["user_id"],
                action="CHANGE_PASSWORD",
                entity_type="user",
                entity_id=userId,
            )
        except Exception:
            pass
        return None
    except ValidationException as e:
        raise HTTPException(status_code=401, detail=e.message)
    except NotFoundException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.patch("/{userId}/avatar", response_model=AvatarUploadResponse, status_code=200)
async def upload_avatar(
    userId: str,
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user)
):
    """
    Upload or update avatar.
    
    Args:
        userId: User ID
        file: Avatar image file
        
    Returns:
        Avatar URL
        
    Raises:
        404: User not found
    """
    try:
        # TODO: Implement file handling
        avatar_url = await UserService.upload_avatar(userId, file.filename)
        return {"avatarUrl": avatar_url}
    except NotFoundException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
