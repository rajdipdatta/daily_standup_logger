from fastapi import APIRouter, HTTPException, Query, Depends
from typing import Optional, List
from app.schemas import (
    ComplianceReportResponse, BlockerFrequencyResponse,
    WeeklySummaryResponse
)
from app.services.report_service import ReportService
from app.dependencies import get_current_user
from app.utils.exceptions import ValidationException

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.get("/compliance", response_model=ComplianceReportResponse, status_code=200)
async def get_compliance_report(
    startDate: str = Query(...),
    endDate: str = Query(...),
    projectId: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user)
):
    """
    Daily compliance rate over a range.
    
    Query Parameters:
        startDate: Start date (YYYY-MM-DD) - required
        endDate: End date (YYYY-MM-DD) - required
        projectId: Optional project filter
        
    Returns:
        Compliance report with daily breakdown
        
    Raises:
        422: Validation error (invalid dates)
    """
    try:
        result = await ReportService.get_compliance_report(startDate, endDate, projectId)
        return result
    except ValidationException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/blocker-frequency", response_model=BlockerFrequencyResponse, status_code=200)
async def get_blocker_frequency_report(
    startDate: str = Query(...),
    endDate: str = Query(...),
    projectId: Optional[str] = Query(None),
    userId: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user)
):
    """
    Blocker count per developer.
    
    Query Parameters:
        startDate: Start date (YYYY-MM-DD) - required
        endDate: End date (YYYY-MM-DD) - required
        projectId: Optional project filter
        userId: Optional developer filter
        
    Returns:
        Blocker frequency data
        
    Raises:
        422: Validation error (invalid dates)
    """
    try:
        result = await ReportService.get_blocker_frequency_report(
            startDate, endDate, projectId, userId
        )
        return result
    except ValidationException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/weekly-summary", response_model=WeeklySummaryResponse, status_code=200)
async def get_weekly_summary_report(
    startDate: str = Query(...),
    endDate: str = Query(...),
    projectId: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user)
):
    """
    Weekly per-project summary.
    
    Query Parameters:
        startDate: Start date (YYYY-MM-DD) - required
        endDate: End date (YYYY-MM-DD) - required
        projectId: Optional project filter
        
    Returns:
        Weekly summary data
        
    Raises:
        422: Validation error (invalid dates)
    """
    try:
        result = await ReportService.get_weekly_summary_report(startDate, endDate, projectId)
        return result
    except ValidationException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
