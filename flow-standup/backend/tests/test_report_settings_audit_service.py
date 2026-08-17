import pytest
import json
from unittest.mock import AsyncMock, patch, MagicMock
from datetime import datetime, timedelta
from app.services.report_service import ReportService, SettingsService, AuditService
from app.utils.exceptions import ValidationException
from app.utils.common import get_current_timestamp


class TestReportService:
    """Unit tests for ReportService."""
    
    @pytest.mark.asyncio
    async def test_get_compliance_report_success(self):
        """
        Test getting compliance report.
        
        Given: Valid date range
        When: get_compliance_report is called
        Then: Should return compliance rate with daily breakdown
        """
        with patch('app.services.report_service.db') as mock_db:
            # Setup
            mock_db._db.execute.return_value = [{"day": "2026-06-05", "submittedCount": 2}]
            mock_db._db.execute_one.return_value = {"expectedCount": 3}
            
            # Act
            result = await ReportService.get_compliance_report("2026-06-01", "2026-06-10")
            
            # Assert
            assert "complianceRate" in result
            assert "dailyData" in result
            assert result["complianceRate"] >= 0
    
    @pytest.mark.asyncio
    async def test_get_compliance_report_invalid_dates(self):
        """
        Test compliance report with invalid dates.
        
        Given: Invalid date format
        When: get_compliance_report is called
        Then: Should raise ValidationException
        """
        # Act & Assert
        with pytest.raises(ValidationException):
            await ReportService.get_compliance_report("invalid-date", "2026-06-10")
    
    @pytest.mark.asyncio
    async def test_get_blocker_frequency_report_success(self):
        """
        Test getting blocker frequency report.
        
        Given: Valid date range
        When: get_blocker_frequency_report is called
        Then: Should return blocker counts per developer
        """
        with patch('app.services.report_service.db') as mock_db:
            # Setup
            mock_db._db.execute.return_value = [{"developerName": "Test User", "blockerCount": 2}]
            
            # Act
            result = await ReportService.get_blocker_frequency_report("2026-06-01", "2026-06-10")
            
            # Assert
            assert "items" in result
            assert result["items"][0]["developerName"] == "Test User"
            assert result["items"][0]["blockerCount"] == 2
    
    @pytest.mark.asyncio
    async def test_get_weekly_summary_report_success(self):
        """
        Test getting weekly summary report.
        
        Given: Valid date range
        When: get_weekly_summary_report is called
        Then: Should return weekly summary data
        """
        with patch('app.services.report_service.db') as mock_db:
            # Setup
            mock_db._db.execute.return_value = [{
                "projectId": "project-123",
                "projectName": "Test Project",
                "weekStartDate": "2026-06-01",
                "submittedCount": 4,
                "blockerCount": 1,
            }]
            mock_db._db.execute_one.return_value = {"memberCount": 2}
            
            # Act
            result = await ReportService.get_weekly_summary_report("2026-06-01", "2026-06-10")
            
            # Assert
            assert "items" in result
            assert result["items"][0]["projectName"] == "Test Project"


class TestSettingsService:
    """Unit tests for SettingsService."""
    
    @pytest.mark.asyncio
    async def test_get_settings_success(self):
        """
        Test getting system settings.
        
        When: get_settings is called
        Then: Should return settings object
        """
        with patch('app.services.report_service.db') as mock_db:
            # Setup
            settings = {
                "id": "settings-123",
                "reminderTime": "09:00",
                "remindersEnabled": True,
                "cutoffTime": "17:00",
                "workingDays": json.dumps(["mon", "tue", "wed", "thu", "fri"]),
                "holidays": json.dumps([]),
                "emailNotificationsEnabled": True,
                "updatedAt": get_current_timestamp(),
            }

            mock_db._db.execute_one.return_value = settings
            
            # Act
            result = await SettingsService.get_settings()
            
            # Assert
            assert result["reminderTime"] == "09:00"
            assert result["remindersEnabled"] is True
            assert isinstance(result["workingDays"], list)
    
    @pytest.mark.asyncio
    async def test_update_settings_success(self):
        """
        Test updating system settings.
        
        Given: Valid settings data
        When: update_settings is called
        Then: Should update and return settings
        """
        with patch('app.services.report_service.db') as mock_db:
            # Setup
            existing_settings = {
                "id": "settings-123",
                "reminderTime": "09:00",
                "remindersEnabled": True,
                "cutoffTime": "17:00",
                "workingDays": json.dumps(["mon", "tue", "wed", "thu", "fri"]),
                "holidays": json.dumps([]),
                "emailNotificationsEnabled": True,
                "updatedAt": get_current_timestamp(),
            }
            updated_settings = {
                "id": "settings-123",
                "reminderTime": "10:00",
                "remindersEnabled": False,
                "cutoffTime": "17:00",
                "workingDays": json.dumps(["mon", "tue", "wed", "thu", "fri"]),
                "holidays": json.dumps([]),
                "emailNotificationsEnabled": True,
                "updatedAt": get_current_timestamp(),
            }

            mock_db._db.execute_one.side_effect = [existing_settings, updated_settings]
            mock_db._db.execute.return_value = None
            
            # Act
            result = await SettingsService.update_settings(
                reminder_time="10:00", reminders_enabled=False
            )
            
            # Assert
            assert result["reminderTime"] == "10:00"
            assert result["remindersEnabled"] is False
    
    @pytest.mark.asyncio
    async def test_update_settings_invalid_time(self):
        """
        Test updating settings with invalid time.
        
        Given: Invalid HH:mm format
        When: update_settings is called
        Then: Should raise ValidationException
        """
        with patch('app.services.report_service.db') as mock_db:
            # Setup
            existing_settings = {
                "id": "settings-123",
                "reminderTime": "09:00",
                "remindersEnabled": True,
                "cutoffTime": "17:00",
                "workingDays": json.dumps(["mon", "tue", "wed", "thu", "fri"]),
                "holidays": json.dumps([]),
                "emailNotificationsEnabled": True,
                "updatedAt": get_current_timestamp(),
            }
            mock_db._db.execute_one.return_value = existing_settings
            
            # Act & Assert
            with pytest.raises(ValidationException):
                await SettingsService.update_settings(reminder_time="invalid-time")


class TestAuditService:
    """Unit tests for AuditService."""
    
    @pytest.mark.asyncio
    async def test_list_audit_logs_success(self):
        """
        Test listing audit logs.
        
        When: list_audit_logs is called
        Then: Should return paginated audit logs
        """
        with patch('app.services.report_service.db') as mock_db:
            # Setup
            mock_db._db.execute_one.return_value = {"total": 1}
            mock_db._db.execute.return_value = [{
                "id": "log-123",
                "actorUserId": "user-123",
                "actorName": "Test User",
                "action": "CREATE",
                "entityType": "STANDUP",
                "entityId": "standup-123",
                "metadata": None,
                "occurredAt": get_current_timestamp(),
            }]
            
            # Act
            result = await AuditService.list_audit_logs(page=1, limit=25)
            
            # Assert
            assert result["total"] == 1
            assert len(result["items"]) == 1
            assert result["items"][0]["action"] == "CREATE"
    
    @pytest.mark.asyncio
    async def test_list_audit_logs_with_filters(self):
        """
        Test listing audit logs with filters.
        
        Given: Filters (actor, action, entityType)
        When: list_audit_logs is called
        Then: Should return filtered audit logs
        """
        with patch('app.services.report_service.db') as mock_db:
            # Setup
            mock_db._db.execute_one.return_value = {"total": 1}
            mock_db._db.execute.return_value = [{
                "id": "log-123",
                "actorUserId": "user-123",
                "actorName": "Test User",
                "action": "UPDATE",
                "entityType": "PROJECT",
                "entityId": "project-123",
                "metadata": None,
                "occurredAt": get_current_timestamp(),
            }]
            
            # Act
            result = await AuditService.list_audit_logs(
                actor_user_id="user-123",
                action="UPDATE",
                entity_type="PROJECT",
                page=1,
                limit=25
            )
            
            # Assert
            assert result["total"] == 1
    
    @pytest.mark.asyncio
    async def test_log_action_success(self):
        """
        Test logging an action.
        
        Given: Valid action data
        When: log_action is called
        Then: Should create and return audit log entry
        """
        with patch('app.services.report_service.db') as mock_db:
            # Setup
            mock_db._db.execute.return_value = None
            
            # Act
            result = await AuditService.log_action(
                "user-123",
                "CREATE",
                "STANDUP",
                entity_id="standup-123",
                project_id="project-123",
                standup_id="standup-123",
                metadata={"projectIds": ["project-123"]}
            )
            
            # Assert
            assert result["action"] == "CREATE"
            assert result["entityType"] == "STANDUP"
            mock_db._db.execute.assert_called_once()
