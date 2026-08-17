import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from app.services.pm_note_service import PMNoteService, NotificationService
from app.utils.exceptions import NotFoundException, ForbiddenException
from app.utils.common import get_current_timestamp


class TestPMNoteService:
    """Unit tests for PMNoteService."""
    
    @pytest.mark.asyncio
    async def test_create_note_success(self):
        """
        Test successful PM note creation.
        
        Given: Valid standup_id and PM user
        When: create_note is called
        Then: Should create and return note, and create notification for developer
        """
        with patch('app.services.pm_note_service.db') as mock_db, \
             patch('app.services.pm_note_service.NotificationService.create_notification', new_callable=AsyncMock) as mock_notify:
            # Setup
            mock_db._db.execute_one.side_effect = [
                {"id": "standup-123", "projectId": "project-123", "userId": "dev-user-123", "pmUserId": "user-456", "projectName": "Test Project"},
                {
                    "id": "note-123",
                    "standupId": "standup-123",
                    "authorUserId": "user-456",
                    "content": "Test note",
                    "createdAt": get_current_timestamp(),
                    "updatedAt": get_current_timestamp(),
                },
            ]
            mock_db._db.execute.return_value = []
            
            # Act
            result = await PMNoteService.create_note("standup-123", "user-456", "Test note")
            
            # Assert
            assert result["id"] == "note-123"
            assert result["content"] == "Test note"
            mock_db._db.execute.assert_called_once()
            mock_notify.assert_called_once_with(
                "dev-user-123",
                "note_added",
                "PM has added a note to your standup for Test Project",
                "/dashboard"
            )
    
    @pytest.mark.asyncio
    async def test_create_note_not_pm(self):
        """
        Test note creation by non-PM.
        
        Given: Valid standup but user is not PM
        When: create_note is called
        Then: Should raise ForbiddenException
        """
        with patch('app.services.pm_note_service.db') as mock_db:
            # Setup
            mock_db._db.execute_one.return_value = {"id": "standup-123", "projectId": "project-123", "pmUserId": "other-pm-123"}
            
            # Act & Assert
            with pytest.raises(ForbiddenException):
                await PMNoteService.create_note("standup-123", "user-456", "Test note")
    
    @pytest.mark.asyncio
    async def test_update_note_success(self):
        """
        Test successful note update.
        
        Given: Valid note and author is owner
        When: update_note is called
        Then: Should update and return note
        """
        with patch('app.services.pm_note_service.db') as mock_db:
            # Setup
            mock_db._db.execute_one.side_effect = [
                {
                    "id": "note-123",
                    "standupId": "standup-123",
                    "authorUserId": "user-456",
                    "content": "Test note",
                    "createdAt": get_current_timestamp(),
                    "updatedAt": get_current_timestamp(),
                },
                {
                    "id": "note-123",
                    "standupId": "standup-123",
                    "authorUserId": "user-456",
                    "content": "Updated note",
                    "createdAt": get_current_timestamp(),
                    "updatedAt": get_current_timestamp(),
                },
            ]
            mock_db._db.execute.return_value = []
            
            # Act
            result = await PMNoteService.update_note(
                "standup-123", "note-123", "user-456", content="Updated note"
            )
            
            # Assert
            assert result["content"] == "Updated note"
            mock_db._db.execute.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_update_note_not_author(self):
        """
        Test note update by non-author.
        
        Given: Valid note but user is not author
        When: update_note is called
        Then: Should raise ForbiddenException
        """
        with patch('app.services.pm_note_service.db') as mock_db:
            # Setup
            mock_db._db.execute_one.return_value = {
                "id": "note-123",
                "standupId": "standup-123",
                "authorUserId": "other-user-123",
                "content": "Test note",
                "createdAt": get_current_timestamp(),
                "updatedAt": get_current_timestamp(),
            }
            
            # Act & Assert
            with pytest.raises(ForbiddenException):
                await PMNoteService.update_note(
                    "standup-123", "note-123", "user-456", content="Updated"
                )
    
    @pytest.mark.asyncio
    async def test_delete_note_success(self):
        """
        Test successful note deletion.
        
        Given: Valid note and author is owner
        When: delete_note is called
        Then: Should delete and return True
        """
        with patch('app.services.pm_note_service.db') as mock_db:
            # Setup
            mock_db._db.execute_one.return_value = {
                "id": "note-123",
                "standupId": "standup-123",
                "authorUserId": "user-456",
                "content": "Test note",
                "createdAt": get_current_timestamp(),
                "updatedAt": get_current_timestamp(),
            }
            mock_db._db.execute.return_value = []
            
            # Act
            result = await PMNoteService.delete_note("standup-123", "note-123", "user-456")
            
            # Assert
            assert result is True
            mock_db._db.execute.assert_called_once()


class TestNotificationService:
    """Unit tests for NotificationService."""
    
    @pytest.mark.asyncio
    async def test_list_notifications_success(self):
        """
        Test listing notifications.
        
        Given: Valid user_id
        When: list_notifications is called
        Then: Should return paginated notifications with unread count
        """
        with patch('app.services.pm_note_service.db') as mock_db:
            # Setup
            mock_db._db.execute_one.side_effect = [{"total": 1}, {"unreadCount": 1}]
            mock_db._db.execute.return_value = [{
                "id": "notif-123",
                "recipientUserId": "user-123",
                "type": "blocker_alert",
                "message": "Test message",
                "actionLink": None,
                "isRead": 0,
                "sentAt": get_current_timestamp(),
            }]
            
            # Act
            result = await NotificationService.list_notifications("user-123", page=1, limit=25)
            
            # Assert
            assert result["total"] == 1
            assert result["unreadCount"] == 1
            assert len(result["items"]) == 1
    
    @pytest.mark.asyncio
    async def test_list_notifications_unread_filter(self):
        """
        Test listing unread notifications.
        
        Given: isRead=false filter
        When: list_notifications is called
        Then: Should return only unread notifications
        """
        with patch('app.services.pm_note_service.db') as mock_db:
            # Setup
            mock_db._db.execute_one.side_effect = [{"total": 1}, {"unreadCount": 1}]
            mock_db._db.execute.return_value = [{
                "id": "notif-123",
                "recipientUserId": "user-123",
                "type": "blocker_alert",
                "message": "Test message",
                "actionLink": None,
                "isRead": 0,
                "sentAt": get_current_timestamp(),
            }]
            
            # Act
            result = await NotificationService.list_notifications(
                "user-123", is_read=False, page=1, limit=25
            )
            
            # Assert
            assert result["total"] == 1
    
    @pytest.mark.asyncio
    async def test_mark_as_read_success(self):
        """
        Test marking notification as read.
        
        Given: Valid notification_id
        When: mark_as_read is called
        Then: Should mark as read and return True
        """
        with patch('app.services.pm_note_service.db') as mock_db:
            # Setup
            mock_db._db.execute_one.return_value = {
                "id": "notif-123",
                "recipientUserId": "user-123",
            }
            mock_db._db.execute.return_value = []
            
            # Act
            result = await NotificationService.mark_as_read("user-123", "notif-123")
            
            # Assert
            assert result is True
            mock_db._db.execute.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_mark_all_as_read_success(self):
        """
        Test marking all notifications as read.
        
        Given: Valid user_id
        When: mark_all_as_read is called
        Then: Should mark all as read and return True
        """
        with patch('app.services.pm_note_service.db') as mock_db:
            # Setup
            mock_db._db.execute.return_value = []
            
            # Act
            result = await NotificationService.mark_all_as_read("user-123")
            
            # Assert
            assert result is True
            mock_db._db.execute.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_create_notification_success(self):
        """
        Test creating notification.
        
        Given: Valid notification data
        When: create_notification is called
        Then: Should create and return notification
        """
        with patch('app.services.pm_note_service.db') as mock_db:
            # Setup
            mock_db._db.execute.return_value = []
            mock_db._db.execute_one.return_value = {
                "id": "notif-123",
                "recipientUserId": "user-123",
                "type": "blocker_alert",
                "message": "Blocker detected",
                "actionLink": "/standups/standup-123",
                "isRead": 0,
                "sentAt": get_current_timestamp(),
            }
            
            # Act
            result = await NotificationService.create_notification(
                "user-123", "blocker_alert", "Blocker detected", "/standups/standup-123"
            )
            
            # Assert
            assert result["type"] == "blocker_alert"
            assert result["message"] == "Blocker detected"
            mock_db._db.execute.assert_called_once()
