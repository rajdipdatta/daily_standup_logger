import pytest
import json
from unittest.mock import AsyncMock, patch, MagicMock
from datetime import datetime, timedelta
from app.services.standup_service import StandupService
from app.utils.exceptions import (
    NotFoundException, ForbiddenException, EditWindowExpiredException, ValidationException
)
from app.utils.common import get_current_timestamp


class TestStandupService:
    """Unit tests for StandupService."""
    
    @pytest.mark.asyncio
    async def test_list_standups_success(self, mock_standup_object, mock_user_object):
        """
        Test listing standups.
        
        Given: Valid user_id
        When: list_standups is called
        Then: Should return paginated standup list
        """
        with patch('app.services.standup_service.db') as mock_db:
            # Setup
            with patch.object(StandupService, "_get_user", AsyncMock(return_value=MagicMock(roles=json.dumps(["developer"])))):
                mock_db._db.execute_one.return_value = {"total": 1}
                mock_db._db.execute.side_effect = [
                    [{
                        "id": "standup-123",
                        "userId": "user-123",
                        "developerName": "Test User",
                        "projectId": "project-123",
                        "projectName": "Test Project",
                        "completedYesterday": "Fixed auth bug",
                        "workingToday": "Working on tests",
                        "blockers": None,
                        "hasBlocker": 0,
                        "blockerResolved": 0,
                        "blockerAcknowledged": 0,
                        "submittedAt": get_current_timestamp(),
                        "editedAt": None,
                        "editWindowExpiresAt": get_current_timestamp() + timedelta(hours=2),
                    }],
                    [],  # notes (empty)
                ]
            
            # Act
                result = await StandupService.list_standups("user-123", page=1, limit=25)
            
            # Assert
            assert result["total"] == 1
            assert len(result["items"]) == 1
            assert result["items"][0]["userId"] == "user-123"
    
    @pytest.mark.asyncio
    async def test_list_standups_with_filters(self, mock_standup_object, mock_user_object):
        """
        Test listing standups with filters.
        
        Given: Date, project, and status filters
        When: list_standups is called with filters
        Then: Should return filtered standups
        """
        with patch('app.services.standup_service.db') as mock_db:
            # Setup
            with patch.object(StandupService, "_get_user", AsyncMock(return_value=MagicMock(roles=json.dumps(["pm"])))):
                mock_db._db.execute_one.return_value = {"total": 1}
                mock_db._db.execute.side_effect = [
                    [{
                        "id": "standup-123",
                        "userId": "user-123",
                        "developerName": "Test User",
                        "projectId": "project-123",
                        "projectName": "Test Project",
                        "completedYesterday": "Fixed auth bug",
                        "workingToday": "Working on tests",
                        "blockers": None,
                        "hasBlocker": 0,
                        "blockerResolved": 0,
                        "blockerAcknowledged": 0,
                        "submittedAt": get_current_timestamp(),
                        "editedAt": None,
                        "editWindowExpiresAt": get_current_timestamp() + timedelta(hours=2),
                    }],
                    [],  # notes (empty)
                ]
            
            # Act
                result = await StandupService.list_standups(
                    "user-123", date="2026-06-05", project_id="project-123", page=1, limit=25
                )
            
            # Assert
            assert result["total"] == 1
    
    @pytest.mark.asyncio
    async def test_create_standup_success(self, mock_standup_object):
        """
        Test successful standup creation.
        
        Given: Valid standup data for user and projects
        When: create_standup is called
        Then: Should create standup with 2-hour edit window
        """
        with patch('app.services.standup_service.db') as mock_db:
            # Setup
            mock_db.project.find_unique = AsyncMock(return_value={"id": "project-123"})
            mock_db.standup.create = AsyncMock(return_value=mock_standup_object)
            with patch.object(StandupService, "_is_project_member", AsyncMock(return_value=True)):
                with patch.object(StandupService, "_get_standup_row", AsyncMock(return_value={
                    "id": "standup-123",
                    "userId": "user-123",
                    "developerName": "Test User",
                    "projectId": "project-123",
                    "projectName": "Test Project",
                    "completedYesterday": "Completed yesterday",
                    "workingToday": "Working today",
                    "blockers": None,
                    "hasBlocker": 0,
                    "blockerResolved": 0,
                    "blockerAcknowledged": 0,
                    "submittedAt": get_current_timestamp(),
                    "editedAt": None,
                    "editWindowExpiresAt": get_current_timestamp() + timedelta(hours=2),
                    "pmUserId": "pm-1",
                })):
            
            # Act
                    result = await StandupService.create_standup(
                        "user-123",
                        ["project-123"],
                        "Completed yesterday",
                        "Working today"
                    )
            
            # Assert
            assert "standup" in result or "id" in result
            assert result.get("userId") == "user-123" or result.get("standups")
    
    @pytest.mark.asyncio
    async def test_create_standup_no_projects(self):
        """
        Test standup creation with no projects.
        
        Given: Empty project list
        When: create_standup is called
        Then: Should raise ValidationException
        """
        # Act & Assert
        with pytest.raises(ValidationException):
            await StandupService.create_standup(
                "user-123",
                [],
                "Completed",
                "Working"
            )
    
    @pytest.mark.asyncio
    async def test_create_standup_invalid_project(self):
        """
        Test standup creation with invalid project.
        
        Given: Non-existent project ID
        When: create_standup is called
        Then: Should raise NotFoundException
        """
        with patch('app.services.standup_service.db') as mock_db:
            # Setup
            mock_db.project.find_unique = AsyncMock(return_value=None)
            
            # Act & Assert
            with pytest.raises(NotFoundException):
                await StandupService.create_standup(
                    "user-123",
                    ["invalid-project"],
                    "Completed",
                    "Working"
                )
    
    @pytest.mark.asyncio
    async def test_create_standup_not_member(self):
        """
        Test standup creation for project user is not member of.
        
        Given: User not a member of project
        When: create_standup is called
        Then: Should raise ForbiddenException
        """
        with patch('app.services.standup_service.db') as mock_db:
            # Setup
            mock_db.project.find_unique = AsyncMock(return_value={"id": "project-123"})
            with patch.object(StandupService, "_is_project_member", AsyncMock(return_value=False)):
            
            # Act & Assert
                with pytest.raises(ForbiddenException):
                    await StandupService.create_standup(
                        "user-123",
                        ["project-123"],
                        "Completed",
                        "Working"
                    )
    
    @pytest.mark.asyncio
    async def test_get_standup_success(self, mock_standup_object, mock_user_object):
        """
        Test fetching standup.
        
        Given: Valid standup_id and user is owner/PM/admin
        When: get_standup is called
        Then: Should return standup
        """
        with patch('app.services.standup_service.db') as mock_db:
            # Setup
            with patch.object(StandupService, "_get_standup_row", AsyncMock(return_value={
                "id": "standup-123",
                "userId": "user-123",
                "developerName": "Test User",
                "projectId": "project-123",
                "projectName": "Test Project",
                "completedYesterday": "Fixed auth bug",
                "workingToday": "Working on tests",
                "blockers": None,
                "hasBlocker": 0,
                "blockerResolved": 0,
                "blockerAcknowledged": 0,
                "submittedAt": get_current_timestamp(),
                "editedAt": None,
                "editWindowExpiresAt": get_current_timestamp() + timedelta(hours=2),
                "pmUserId": "user-456",
            })):
                with patch.object(StandupService, "_get_user", AsyncMock(return_value=MagicMock(roles=json.dumps(["admin"])))):
            
            # Act
                    result = await StandupService.get_standup("standup-123", "user-123")
            
            # Assert
            assert result["id"] == "standup-123"
            assert result["userId"] == "user-123"
    
    @pytest.mark.asyncio
    async def test_get_standup_not_found(self):
        """
        Test fetching non-existent standup.
        
        Given: Invalid standup_id
        When: get_standup is called
        Then: Should raise NotFoundException
        """
        with patch('app.services.standup_service.db') as mock_db:
            # Setup
            with patch.object(StandupService, "_get_standup_row", AsyncMock(side_effect=NotFoundException("not found"))):
            
            # Act & Assert
                with pytest.raises(NotFoundException):
                    await StandupService.get_standup("invalid-id", "user-123")
    
    @pytest.mark.asyncio
    async def test_get_standup_forbidden(self, mock_standup_object, mock_user_object):
        """
        Test fetching standup without permission.
        
        Given: Valid standup but user lacks permission
        When: get_standup is called
        Then: Should raise ForbiddenException
        """
        with patch('app.services.standup_service.db') as mock_db:
            # Setup
            with patch.object(StandupService, "_get_standup_row", AsyncMock(return_value={
                "id": "standup-123",
                "userId": "other-user-123",
                "developerName": "Test User",
                "projectId": "project-123",
                "projectName": "Test Project",
                "completedYesterday": "Fixed auth bug",
                "workingToday": "Working on tests",
                "blockers": None,
                "hasBlocker": 0,
                "blockerResolved": 0,
                "blockerAcknowledged": 0,
                "submittedAt": get_current_timestamp(),
                "editedAt": None,
                "editWindowExpiresAt": get_current_timestamp() + timedelta(hours=2),
                "pmUserId": "pm-user-123",
            })):
                with patch.object(StandupService, "_get_user", AsyncMock(return_value=MagicMock(roles=json.dumps(["developer"])))):
            
            # Act & Assert
                    with pytest.raises(ForbiddenException):
                        await StandupService.get_standup("standup-123", "user-123")
    
    @pytest.mark.asyncio
    async def test_update_standup_success(self, mock_standup_object):
        """
        Test successful standup update within edit window.
        
        Given: Valid standup_id, owner user, and within 2-hour window
        When: update_standup is called
        Then: Should update standup
        """
        with patch('app.services.standup_service.db') as mock_db:
            # Setup
            mock_db.standup.update = AsyncMock(return_value={})
            now = get_current_timestamp()
            with patch.object(StandupService, "_get_standup_row", AsyncMock(side_effect=[
                {
                    "id": "standup-123",
                    "userId": "user-123",
                    "developerName": "Test User",
                    "projectId": "project-123",
                    "projectName": "Test Project",
                    "completedYesterday": "Fixed auth bug",
                    "workingToday": "Working on tests",
                    "blockers": None,
                    "hasBlocker": 0,
                    "blockerResolved": 0,
                    "blockerAcknowledged": 0,
                    "submittedAt": now,
                    "editedAt": None,
                    "editWindowExpiresAt": (now + timedelta(hours=1)).isoformat(),
                    "pmUserId": "pm-user-123",
                },
                {
                    "id": "standup-123",
                    "userId": "user-123",
                    "developerName": "Test User",
                    "projectId": "project-123",
                    "projectName": "Test Project",
                    "completedYesterday": "Updated yesterday",
                    "workingToday": "Working on tests",
                    "blockers": None,
                    "hasBlocker": 0,
                    "blockerResolved": 0,
                    "blockerAcknowledged": 0,
                    "submittedAt": now,
                    "editedAt": now,
                    "editWindowExpiresAt": (now + timedelta(hours=1)).isoformat(),
                    "pmUserId": "pm-user-123",
                }
            ])):
            
            # Act
                result = await StandupService.update_standup(
                    "standup-123", "user-123", completed_yesterday="Updated yesterday"
                )
            
            # Assert
            assert result["completedYesterday"] == "Updated yesterday"
    
    @pytest.mark.asyncio
    async def test_update_standup_edit_window_expired(self, mock_standup_object):
        """
        Test standup update after edit window expires.
        
        Given: Valid standup but 2-hour window has passed
        When: update_standup is called
        Then: Should raise EditWindowExpiredException
        """
        with patch('app.services.standup_service.db') as mock_db:
            # Setup
            now = get_current_timestamp()
            with patch.object(StandupService, "_get_standup_row", AsyncMock(return_value={
                "id": "standup-123",
                "userId": "user-123",
                "developerName": "Test User",
                "projectId": "project-123",
                "projectName": "Test Project",
                "completedYesterday": "Fixed auth bug",
                "workingToday": "Working on tests",
                "blockers": None,
                "hasBlocker": 0,
                "blockerResolved": 0,
                "blockerAcknowledged": 0,
                "submittedAt": now,
                "editedAt": None,
                "editWindowExpiresAt": (now - timedelta(hours=1)).isoformat(),
                "pmUserId": "pm-user-123",
            })):
            
            # Act & Assert
                with pytest.raises(EditWindowExpiredException):
                    await StandupService.update_standup(
                        "standup-123", "user-123", completed_yesterday="Updated"
                    )
    
    @pytest.mark.asyncio
    async def test_update_standup_not_owner(self, mock_standup_object):
        """
        Test standup update by non-owner.
        
        Given: Valid standup but user is not owner
        When: update_standup is called
        Then: Should raise ForbiddenException
        """
        with patch('app.services.standup_service.db') as mock_db:
            # Setup
            with patch.object(StandupService, "_get_standup_row", AsyncMock(return_value={
                "id": "standup-123",
                "userId": "other-user-123",
                "developerName": "Test User",
                "projectId": "project-123",
                "projectName": "Test Project",
                "completedYesterday": "Fixed auth bug",
                "workingToday": "Working on tests",
                "blockers": None,
                "hasBlocker": 0,
                "blockerResolved": 0,
                "blockerAcknowledged": 0,
                "submittedAt": get_current_timestamp(),
                "editedAt": None,
                "editWindowExpiresAt": (get_current_timestamp() + timedelta(hours=1)).isoformat(),
                "pmUserId": "pm-user-123",
            })):
            
            # Act & Assert
                with pytest.raises(ForbiddenException):
                    await StandupService.update_standup(
                        "standup-123", "user-123", completed_yesterday="Updated"
                    )
    
    @pytest.mark.asyncio
    async def test_resolve_blocker_success(self, mock_standup_object):
        """
        Test successful blocker resolution.
        
        Given: Valid standup with blocker and owner user
        When: resolve_blocker is called
        Then: Should mark blocker as resolved
        """
        with patch('app.services.standup_service.db') as mock_db:
            # Setup
            mock_db.standup.update = AsyncMock(return_value={})
            with patch.object(StandupService, "_get_standup_row", AsyncMock(side_effect=[
                {
                    "id": "standup-123",
                    "userId": "user-123",
                    "developerName": "Test User",
                    "projectId": "project-123",
                    "projectName": "Test Project",
                    "completedYesterday": "Fixed auth bug",
                    "workingToday": "Working on tests",
                    "blockers": "x",
                    "hasBlocker": 1,
                    "blockerResolved": 0,
                    "blockerAcknowledged": 0,
                    "submittedAt": get_current_timestamp(),
                    "editedAt": None,
                    "editWindowExpiresAt": (get_current_timestamp() + timedelta(hours=1)).isoformat(),
                    "pmUserId": "pm-user-123",
                },
                {
                    "id": "standup-123",
                    "userId": "user-123",
                    "developerName": "Test User",
                    "projectId": "project-123",
                    "projectName": "Test Project",
                    "completedYesterday": "Fixed auth bug",
                    "workingToday": "Working on tests",
                    "blockers": "x",
                    "hasBlocker": 1,
                    "blockerResolved": 1,
                    "blockerAcknowledged": 0,
                    "submittedAt": get_current_timestamp(),
                    "editedAt": None,
                    "editWindowExpiresAt": (get_current_timestamp() + timedelta(hours=1)).isoformat(),
                    "pmUserId": "pm-user-123",
                }
            ])):
            
            # Act
                result = await StandupService.resolve_blocker("standup-123", "user-123")
            
            # Assert
            assert result["blockerResolved"] is True
    
    @pytest.mark.asyncio
    async def test_acknowledge_blocker_success(self, mock_standup_object):
        """
        Test successful blocker acknowledgment.
        
        Given: Valid standup with blocker and PM user
        When: acknowledge_blocker is called
        Then: Should mark blocker as acknowledged
        """
        with patch('app.services.standup_service.db') as mock_db:
            # Setup
            mock_db.standup.update = AsyncMock(return_value={})
            with patch.object(StandupService, "_get_standup_row", AsyncMock(side_effect=[
                {
                    "id": "standup-123",
                    "userId": "user-123",
                    "developerName": "Test User",
                    "projectId": "project-123",
                    "projectName": "Test Project",
                    "completedYesterday": "Fixed auth bug",
                    "workingToday": "Working on tests",
                    "blockers": "x",
                    "hasBlocker": 1,
                    "blockerResolved": 0,
                    "blockerAcknowledged": 0,
                    "submittedAt": get_current_timestamp(),
                    "editedAt": None,
                    "editWindowExpiresAt": (get_current_timestamp() + timedelta(hours=1)).isoformat(),
                    "pmUserId": "user-123",
                },
                {
                    "id": "standup-123",
                    "userId": "user-123",
                    "developerName": "Test User",
                    "projectId": "project-123",
                    "projectName": "Test Project",
                    "completedYesterday": "Fixed auth bug",
                    "workingToday": "Working on tests",
                    "blockers": "x",
                    "hasBlocker": 1,
                    "blockerResolved": 0,
                    "blockerAcknowledged": 1,
                    "submittedAt": get_current_timestamp(),
                    "editedAt": None,
                    "editWindowExpiresAt": (get_current_timestamp() + timedelta(hours=1)).isoformat(),
                    "pmUserId": "user-123",
                }
            ])):
            
            # Act
                result = await StandupService.acknowledge_blocker("standup-123", "user-123")
            
            # Assert
            assert result["blockerAcknowledged"] is True
    
    @pytest.mark.asyncio
    async def test_acknowledge_blocker_not_pm(self, mock_standup_object):
        """
        Test blocker acknowledgment by non-PM.
        
        Given: Valid standup but user is not PM
        When: acknowledge_blocker is called
        Then: Should raise ForbiddenException
        """
        with patch('app.services.standup_service.db') as mock_db:
            # Setup
            with patch.object(StandupService, "_get_standup_row", AsyncMock(return_value={
                "id": "standup-123",
                "userId": "user-123",
                "developerName": "Test User",
                "projectId": "project-123",
                "projectName": "Test Project",
                "completedYesterday": "Fixed auth bug",
                "workingToday": "Working on tests",
                "blockers": "x",
                "hasBlocker": 1,
                "blockerResolved": 0,
                "blockerAcknowledged": 0,
                "submittedAt": get_current_timestamp(),
                "editedAt": None,
                "editWindowExpiresAt": (get_current_timestamp() + timedelta(hours=1)).isoformat(),
                "pmUserId": "other-pm-123",
            })):
            
            # Act & Assert
                with pytest.raises(ForbiddenException):
                    await StandupService.acknowledge_blocker("standup-123", "user-123")
    
    @pytest.mark.asyncio
    async def test_export_standups_invalid_dates(self):
        """
        Test standup export with invalid dates.
        
        Given: Invalid date format
        When: export_standups is called
        Then: Should raise ValidationException
        """
        # Act & Assert
        with pytest.raises(ValidationException):
            await StandupService.export_standups(
                "invalid-date", "2026-06-10", "csv"
            )
