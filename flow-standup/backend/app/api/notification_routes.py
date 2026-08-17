from fastapi import APIRouter, HTTPException, Query, Depends
from typing import Optional
from app.schemas import NotificationResponse, NotificationListResponse
from app.services.pm_note_service import NotificationService
from app.dependencies import get_current_user
from app.utils.exceptions import NotFoundException

router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.get("", response_model=NotificationListResponse, status_code=200)
async def list_notifications(
    isRead: Optional[bool] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(25, ge=1, le=100),
    current_user: dict = Depends(get_current_user)
):
    """
    List notifications for the current user.
    
    Query Parameters:
        isRead: Filter by read status
        page: Page number
        limit: Items per page
        
    Returns:
        Paginated notifications with unread count
    """
    try:
        result = await NotificationService.list_notifications(
            current_user["user_id"], isRead, page, limit
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.patch("/{notificationId}/read", status_code=204)
async def mark_as_read(
    notificationId: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Mark a notification as read.
    
    Args:
        notificationId: Notification ID
        
    Returns:
        204 No Content
        
    Raises:
        404: Notification not found
    """
    try:
        await NotificationService.mark_as_read(current_user["user_id"], notificationId)
        return None
    except NotFoundException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.patch("/read-all", status_code=204)
async def mark_all_as_read(
    current_user: dict = Depends(get_current_user)
):
    """
    Mark all of current user's notifications as read.
    
    Returns:
        204 No Content
    """
    try:
        await NotificationService.mark_all_as_read(current_user["user_id"])
        return None
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
