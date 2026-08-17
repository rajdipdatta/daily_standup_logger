from fastapi import APIRouter, HTTPException, Depends
from typing import Optional
from app.schemas import PMNoteResponse, PMNoteCreate, PMNoteUpdate
from app.services.pm_note_service import PMNoteService
from app.dependencies import get_current_user
from app.utils.exceptions import NotFoundException, ForbiddenException

router = APIRouter(prefix="/standups", tags=["PMNotes"])


@router.post("/{standupId}/notes", response_model=PMNoteResponse, status_code=201)
async def create_pm_note(
    standupId: str,
    request: PMNoteCreate,
    current_user: dict = Depends(get_current_user)
):
    """
    Add a private PM note to a standup.
    
    Args:
        standupId: Standup ID
        request: Note content
        
    Returns:
        Created note
        
    Raises:
        403: Not PM of project
        404: Standup not found
    """
    try:
        note = await PMNoteService.create_note(
            standupId,
            current_user["user_id"],
            request.content
        )
        return note
    except NotFoundException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except ForbiddenException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.patch("/{standupId}/notes/{noteId}", response_model=PMNoteResponse, status_code=200)
async def update_pm_note(
    standupId: str,
    noteId: str,
    request: PMNoteUpdate,
    current_user: dict = Depends(get_current_user)
):
    """
    Edit own PM note.
    
    Args:
        standupId: Standup ID
        noteId: Note ID
        request: Updated note details
        
    Returns:
        Updated note
        
    Raises:
        403: Not note author
        404: Note not found
    """
    try:
        note = await PMNoteService.update_note(
            standupId,
            noteId,
            current_user["user_id"],
            request.content
        )
        return note
    except NotFoundException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except ForbiddenException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{standupId}/notes/{noteId}", status_code=204)
async def delete_pm_note(
    standupId: str,
    noteId: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Delete own PM note.
    
    Args:
        standupId: Standup ID
        noteId: Note ID
        
    Returns:
        204 No Content
        
    Raises:
        403: Not note author
        404: Note not found
    """
    try:
        await PMNoteService.delete_note(standupId, noteId, current_user["user_id"])
        return None
    except NotFoundException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except ForbiddenException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
