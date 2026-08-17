from fastapi import APIRouter, HTTPException, Depends
from typing import Optional, List
from app.schemas import SystemSettingsResponse, SystemSettingsUpdate
from app.services.report_service import SettingsService, AuditService
from app.dependencies import get_current_user, get_current_admin_user
from app.utils.exceptions import ValidationException

router = APIRouter(prefix="/settings", tags=["Settings"])


@router.get("", response_model=SystemSettingsResponse, status_code=200)
async def get_settings(
    current_user: dict = Depends(get_current_admin_user)
):
    """
    Retrieve system settings (Admin only).
    
    Returns:
        System settings
    """
    try:
        settings = await SettingsService.get_settings()
        return settings
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.patch("", response_model=SystemSettingsResponse, status_code=200)
async def update_settings(
    request: SystemSettingsUpdate,
    current_user: dict = Depends(get_current_admin_user)
):
    """
    Update system settings (Admin only).
    
    Args:
        request: Updated settings
        
    Returns:
        Updated settings
        
    Raises:
        422: Validation error
    """
    try:
        settings = await SettingsService.update_settings(
            request.reminderTime,
            request.remindersEnabled,
            request.cutoffTime,
            request.workingDays,
            request.holidays,
            request.emailNotificationsEnabled
        )
        try:
            await AuditService.log_action(
                actor_user_id=current_user["user_id"],
                action="UPDATE_SETTINGS",
                entity_type="settings",
                entity_id=settings.get("id"),
            )
        except Exception:
            pass
        return settings
    except ValidationException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
