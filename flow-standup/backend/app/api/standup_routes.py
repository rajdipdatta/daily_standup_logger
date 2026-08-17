from fastapi import APIRouter, HTTPException, Query, Depends
from fastapi.responses import StreamingResponse
from typing import Optional, List
from app.schemas import (
    StandupResponse, StandupCreate, StandupUpdate, StandupListResponse
)
from app.services.standup_service import StandupService
from app.dependencies import get_current_user
from app.utils.exceptions import (
    NotFoundException, ForbiddenException, EditWindowExpiredException, ValidationException
)

router = APIRouter(prefix="/standups", tags=["Standups"])


@router.get("", response_model=StandupListResponse, status_code=200)
async def list_standups(
    date: Optional[str] = Query(None),
    projectId: Optional[str] = Query(None),
    userId: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(25, ge=1, le=100),
    current_user: dict = Depends(get_current_user)
):
    """
    List standups (own or team).
    
    Query Parameters:
        date: Filter by date (YYYY-MM-DD)
        projectId: Filter by project
        userId: Filter by user
        status: Filter by status (submitted/missing)
        page: Page number
        limit: Items per page
        
    Returns:
        Paginated standups
    """
    try:
        result = await StandupService.list_standups(
            current_user["user_id"], date, projectId, userId, status, page, limit
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("", response_model=StandupResponse, status_code=201)
async def create_standup(
    request: StandupCreate,
    current_user: dict = Depends(get_current_user)
):
    """
    Submit a new standup entry.
    
    Args:
        request: Standup details
        
    Returns:
        Created standup
        
    Raises:
        422: Validation error
    """
    try:
        standup = await StandupService.create_standup(
            current_user["user_id"],
            request.projectIds,
            request.completedYesterday,
            request.workingToday,
            request.blockers,
            request.hasBlocker
        )
        return standup
    except ValidationException as e:
        raise HTTPException(status_code=e.status_code, detail={"error": e.message, "fields": e.fields})
    except NotFoundException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{standupId}", response_model=StandupResponse, status_code=200)
async def get_standup(
    standupId: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Get a single standup.
    
    Args:
        standupId: Standup ID
        
    Returns:
        Standup details
        
    Raises:
        404: Standup not found
    """
    try:
        standup = await StandupService.get_standup(standupId, current_user["user_id"])
        return standup
    except NotFoundException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except ForbiddenException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.patch("/{standupId}", response_model=StandupResponse, status_code=200)
async def update_standup(
    standupId: str,
    request: StandupUpdate,
    current_user: dict = Depends(get_current_user)
):
    """
    Edit standup within the 2-hour edit window.
    
    Args:
        standupId: Standup ID
        request: Updated standup details
        
    Returns:
        Updated standup
        
    Raises:
        403: Edit window has expired
        404: Standup not found
    """
    try:
        standup = await StandupService.update_standup(
            standupId,
            current_user["user_id"],
            request.completedYesterday,
            request.workingToday,
            request.blockers,
            request.hasBlocker
        )
        return standup
    except EditWindowExpiredException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except NotFoundException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except ForbiddenException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.patch("/{standupId}/resolve-blocker", response_model=StandupResponse, status_code=200)
async def resolve_blocker(
    standupId: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Mark blocker as resolved (developer only).
    
    Args:
        standupId: Standup ID
        
    Returns:
        Updated standup
        
    Raises:
        403: Not authorized
        404: Standup not found
    """
    try:
        standup = await StandupService.resolve_blocker(standupId, current_user["user_id"])
        return standup
    except NotFoundException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except ForbiddenException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.patch("/{standupId}/acknowledge-blocker", response_model=StandupResponse, status_code=200)
async def acknowledge_blocker(
    standupId: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Acknowledge blocker (PM only).
    
    Args:
        standupId: Standup ID
        
    Returns:
        Updated standup
        
    Raises:
        403: Not PM of project
        404: Standup not found
    """
    try:
        standup = await StandupService.acknowledge_blocker(standupId, current_user["user_id"])
        return standup
    except NotFoundException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except ForbiddenException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/export", status_code=200)
async def export_standups(
    startDate: str = Query(...),
    endDate: str = Query(...),
    projectIds: Optional[List[str]] = Query(None),
    format: str = Query(...),
    current_user: dict = Depends(get_current_user)
):
    """
    Export standups (CSV or PDF).
    
    Query Parameters:
        startDate: Start date (YYYY-MM-DD)
        endDate: End date (YYYY-MM-DD)
        projectIds: Optional project IDs to filter
        format: Export format (csv or pdf)
        
    Returns:
        Binary export file
        
    Raises:
        422: Validation error
    """
    try:
        data = await StandupService.export_standups(startDate, endDate, format, projectIds)
        
        if format == "csv":
            media_type = "text/csv"
            filename = "standups.csv"
        else:
            media_type = "application/pdf"
            filename = "standups.pdf"
        
        return StreamingResponse(
            iter([data]),
            media_type=media_type,
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )
    except ValidationException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
