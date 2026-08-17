from fastapi import APIRouter, HTTPException, Query, Depends
from typing import Optional
from app.schemas import AuditLogListResponse
from app.services.report_service import AuditService
from app.dependencies import get_current_admin_user

router = APIRouter(prefix="/audit-logs", tags=["Audit"])


@router.get("", response_model=AuditLogListResponse, status_code=200)
async def list_audit_logs(
    actorUserId: Optional[str] = Query(None),
    action: Optional[str] = Query(None),
    entityType: Optional[str] = Query(None),
    startDate: Optional[str] = Query(None),
    endDate: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(25, ge=1, le=100),
    current_user: dict = Depends(get_current_admin_user)
):
    """
    List audit events (Admin only).
    
    Query Parameters:
        actorUserId: Filter by actor user ID
        action: Filter by action
        entityType: Filter by entity type
        startDate: Filter by start date (YYYY-MM-DD)
        endDate: Filter by end date (YYYY-MM-DD)
        page: Page number
        limit: Items per page
        
    Returns:
        Paginated audit logs
    """
    try:
        result = await AuditService.list_audit_logs(
            actorUserId, action, entityType, startDate, endDate, page, limit
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
