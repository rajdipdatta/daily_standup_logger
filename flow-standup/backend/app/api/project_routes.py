from fastapi import APIRouter, HTTPException, Query, Depends
from typing import Optional, List
from app.schemas import (
    ProjectResponse, ProjectCreate, ProjectUpdate, AddProjectMembersRequest,
    AddProjectMembersResponse
)
from app.services.project_service import ProjectService
from app.services.report_service import AuditService
from app.dependencies import get_current_user, get_current_admin_user
from app.utils.exceptions import NotFoundException, ConflictException, ValidationException

router = APIRouter(prefix="/projects", tags=["Projects"])


@router.get("", status_code=200)
async def list_projects(
    search: Optional[str] = Query(None),
    isArchived: Optional[bool] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(25, ge=1, le=100),
    current_user: dict = Depends(get_current_user)
):
    """
    List projects.
    
    Query Parameters:
        search: Search by project name
        isArchived: Filter by archived status
        page: Page number
        limit: Items per page
        
    Returns:
        Paginated projects
    """
    try:
        result = await ProjectService.list_projects(search, isArchived, page, limit)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("", response_model=ProjectResponse, status_code=201)
async def create_project(
    request: ProjectCreate,
    current_user: dict = Depends(get_current_admin_user)
):
    """
    Create a project (Admin only).
    
    Args:
        request: Project creation details
        
    Returns:
        Created project
        
    Raises:
        422: Validation error
    """
    try:
        project = await ProjectService.create_project(
            request.name,
            request.pmUserId,
            request.description,
            request.memberIds
        )
        try:
            await AuditService.log_action(
                actor_user_id=current_user["user_id"],
                action="CREATE_PROJECT",
                entity_type="project",
                entity_id=project["id"],
                project_id=project["id"],
            )
        except Exception:
            pass
        return project
    except ValidationException as e:
        raise HTTPException(status_code=e.status_code, detail={"error": e.message, "fields": e.fields})
    except NotFoundException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{projectId}", response_model=ProjectResponse, status_code=200)
async def get_project(
    projectId: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Get a project.
    
    Args:
        projectId: Project ID
        
    Returns:
        Project details
        
    Raises:
        404: Project not found
    """
    try:
        project = await ProjectService.get_project(projectId)
        return project
    except NotFoundException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.patch("/{projectId}", response_model=ProjectResponse, status_code=200)
async def update_project(
    projectId: str,
    request: ProjectUpdate,
    current_user: dict = Depends(get_current_admin_user)
):
    """
    Update project (Admin only).
    
    Args:
        projectId: Project ID
        request: Updated project details
        
    Returns:
        Updated project
        
    Raises:
        404: Project not found
    """
    try:
        project = await ProjectService.update_project(
            projectId,
            request.name,
            request.description,
            request.pmUserId,
            request.memberIds
        )
        try:
            await AuditService.log_action(
                actor_user_id=current_user["user_id"],
                action="UPDATE_PROJECT",
                entity_type="project",
                entity_id=projectId,
                project_id=projectId,
            )
        except Exception:
            pass
        return project
    except NotFoundException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{projectId}", status_code=204)
async def delete_project(
    projectId: str,
    current_user: dict = Depends(get_current_admin_user)
):
    """
    Delete project (Admin only).
    
    Args:
        projectId: Project ID
        
    Returns:
        204 No Content
    """
    try:
        await ProjectService.delete_project(projectId)
        try:
            await AuditService.log_action(
                actor_user_id=current_user["user_id"],
                action="DELETE_PROJECT",
                entity_type="project",
                entity_id=projectId,
            )
        except Exception:
            pass
        return None
    except NotFoundException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.patch("/{projectId}/archive", response_model=ProjectResponse, status_code=200)
async def archive_project(
    projectId: str,
    current_user: dict = Depends(get_current_admin_user)
):
    """
    Archive project (Admin only).
    
    Args:
        projectId: Project ID
        
    Returns:
        Archived project
        
    Raises:
        404: Project not found
    """
    try:
        project = await ProjectService.archive_project(projectId)
        try:
            await AuditService.log_action(
                actor_user_id=current_user["user_id"],
                action="ARCHIVE_PROJECT",
                entity_type="project",
                entity_id=projectId,
                project_id=projectId,
            )
        except Exception:
            pass
        return project
    except NotFoundException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{projectId}/members", response_model=AddProjectMembersResponse, status_code=200)
async def add_members(
    projectId: str,
    request: AddProjectMembersRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    Add members to project.
    
    Args:
        projectId: Project ID
        request: User IDs to add
        
    Returns:
        Count of members added
        
    Raises:
        404: Project or users not found
    """
    try:
        result = await ProjectService.add_members(projectId, request.userIds)
        try:
            await AuditService.log_action(
                actor_user_id=current_user["user_id"],
                action="ADD_PROJECT_MEMBERS",
                entity_type="project",
                entity_id=projectId,
                project_id=projectId,
                metadata={"userIds": request.userIds, "addedCount": result.get("addedCount", 0)},
            )
        except Exception:
            pass
        return result
    except NotFoundException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{projectId}/members/{userId}", status_code=204)
async def remove_member(
    projectId: str,
    userId: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Remove member from project.
    
    Args:
        projectId: Project ID
        userId: User ID to remove
        
    Returns:
        204 No Content
    """
    try:
        await ProjectService.remove_member(projectId, userId)
        try:
            await AuditService.log_action(
                actor_user_id=current_user["user_id"],
                action="REMOVE_PROJECT_MEMBER",
                entity_type="project",
                entity_id=projectId,
                project_id=projectId,
                metadata={"userId": userId},
            )
        except Exception:
            pass
        return None
    except NotFoundException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
