import pytest
import json
from unittest.mock import AsyncMock, patch, MagicMock
from app.services.user_service import UserService
from app.utils.exceptions import NotFoundException, ConflictException, ValidationException
from app.utils.auth import hash_password
from app.utils.common import get_current_timestamp


class TestUserService:
    """Unit tests for UserService."""

    @staticmethod
    def _mock_sqlite_user_row(**overrides):
        row = {
            "id": "user-123",
            "email": "test@example.com",
            "fullName": "Test User",
            "roles": json.dumps(["developer"]),
            "isActive": True,
            "avatarUrl": None,
            "lastLoginAt": None,
            "createdAt": get_current_timestamp(),
            "updatedAt": get_current_timestamp(),
        }
        row.update(overrides)
        return row
    
    @pytest.mark.asyncio
    async def test_list_users_success(self, mock_user_object):
        """
        Test listing users.
        
        Given: No filters
        When: list_users is called
        Then: Should return paginated user list
        """
        with patch('app.services.user_service.db') as mock_db:
            # Setup
            mock_db._db.execute_one.return_value = {"total": 1}
            mock_db._db.execute.return_value = [self._mock_sqlite_user_row()]
            
            # Act
            result = await UserService.list_users(page=1, limit=25)
            
            # Assert
            assert result["total"] == 1
            assert result["page"] == 1
            assert len(result["items"]) == 1
            assert result["items"][0]["email"] == "test@example.com"
    
    @pytest.mark.asyncio
    async def test_list_users_with_search(self, mock_user_object):
        """
        Test listing users with search filter.
        
        Given: Search query
        When: list_users is called with search
        Then: Should return filtered users
        """
        with patch('app.services.user_service.db') as mock_db:
            # Setup
            mock_db._db.execute_one.return_value = {"total": 1}
            mock_db._db.execute.return_value = [self._mock_sqlite_user_row(fullName="Search Match")]
            
            # Act
            result = await UserService.list_users(search="Search", page=1, limit=25)
            
            # Assert
            assert result["total"] == 1
            assert len(result["items"]) == 1
    
    @pytest.mark.asyncio
    async def test_list_users_with_role_filter(self, mock_user_object):
        """
        Test listing users filtered by role.
        
        Given: Role filter
        When: list_users is called with role
        Then: Should return users with specified role
        """
        with patch('app.services.user_service.db') as mock_db:
            # Setup
            mock_db._db.execute_one.return_value = {"total": 1}
            mock_db._db.execute.return_value = [self._mock_sqlite_user_row(roles=json.dumps(["developer", "pm"]))]
            
            # Act
            result = await UserService.list_users(role="developer", page=1, limit=25)
            
            # Assert
            assert result["total"] == 1
            assert len(result["items"]) == 1
    
    @pytest.mark.asyncio
    async def test_create_user_success(self):
        """
        Test successful user creation.
        
        Given: Valid user data
        When: create_user is called
        Then: Should create and return user
        """
        with patch('app.services.user_service.db') as mock_db:
            # Setup
            new_user = MagicMock(
                id="user-new",
                email="newuser@example.com",
                fullName="New User",
                roles=json.dumps(["developer"]),
                isActive=True,
                createdAt=get_current_timestamp(),
                updatedAt=get_current_timestamp()
            )
            mock_db.user.find_unique = AsyncMock(return_value=None)
            mock_db.user.create = AsyncMock(return_value=new_user)
            
            # Act
            result = await UserService.create_user(
                "New User", "newuser@example.com", "password123", ["developer"]
            )
            
            # Assert
            assert result["email"] == "newuser@example.com"
            assert result["fullName"] == "New User"
            mock_db.user.create.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_create_user_duplicate_email(self):
        """
        Test user creation with duplicate email.
        
        Given: Email already exists
        When: create_user is called
        Then: Should raise ConflictException
        """
        with patch('app.services.user_service.db') as mock_db:
            # Setup
            mock_db.user.find_unique = AsyncMock(return_value=MagicMock())
            
            # Act & Assert
            with pytest.raises(ConflictException):
                await UserService.create_user(
                    "Test User", "existing@example.com", "password123", ["developer"]
                )
    
    @pytest.mark.asyncio
    async def test_get_user_success(self, mock_user_object):
        """
        Test fetching user by ID.
        
        Given: Valid user_id
        When: get_user is called
        Then: Should return user
        """
        with patch('app.services.user_service.db') as mock_db:
            # Setup
            mock_user_object.fullName = "Test User"
            mock_user_object.isActive = True
            mock_user_object.createdAt = get_current_timestamp()
            mock_user_object.updatedAt = get_current_timestamp()
            mock_db.user.find_unique = AsyncMock(return_value=mock_user_object)
            
            # Act
            result = await UserService.get_user("user-123")
            
            # Assert
            assert result["id"] == "user-123"
            assert result["email"] == "test@example.com"
    
    @pytest.mark.asyncio
    async def test_get_user_not_found(self):
        """
        Test fetching non-existent user.
        
        Given: Invalid user_id
        When: get_user is called
        Then: Should raise NotFoundException
        """
        with patch('app.services.user_service.db') as mock_db:
            # Setup
            mock_db.user.find_unique = AsyncMock(return_value=None)
            
            # Act & Assert
            with pytest.raises(NotFoundException):
                await UserService.get_user("nonexistent-id")
    
    @pytest.mark.asyncio
    async def test_update_user_success(self, mock_user_object):
        """
        Test successful user update.
        
        Given: Valid user_id and update data
        When: update_user is called
        Then: Should update and return user
        """
        with patch('app.services.user_service.db') as mock_db:
            # Setup
            updated_user = mock_user_object
            updated_user.fullName = "Updated User"
            updated_user.isActive = True
            updated_user.createdAt = get_current_timestamp()
            updated_user.updatedAt = get_current_timestamp()
            mock_db.user.find_unique = AsyncMock(return_value=mock_user_object)
            mock_db.user.update = AsyncMock(return_value=updated_user)
            
            # Act
            result = await UserService.update_user(
                "user-123", full_name="Updated User"
            )
            
            # Assert
            assert result["fullName"] == "Updated User"
            mock_db.user.update.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_update_user_not_found(self):
        """
        Test updating non-existent user.
        
        Given: Invalid user_id
        When: update_user is called
        Then: Should raise NotFoundException
        """
        with patch('app.services.user_service.db') as mock_db:
            # Setup
            mock_db.user.find_unique = AsyncMock(return_value=None)
            
            # Act & Assert
            with pytest.raises(NotFoundException):
                await UserService.update_user("nonexistent-id", full_name="Updated")
    
    @pytest.mark.asyncio
    async def test_change_password_success(self, mock_user_object):
        """
        Test successful password change.
        
        Given: Valid current password and new password
        When: change_password is called
        Then: Should return True
        """
        with patch('app.services.user_service.db') as mock_db:
            # Setup
            mock_user_object.passwordHash = hash_password("password123")
            mock_db.user.find_unique = AsyncMock(return_value=mock_user_object)
            mock_db.user.update = AsyncMock(return_value=mock_user_object)
            
            # Act
            result = await UserService.change_password(
                "user-123", "password123", "newpassword123"
            )
            
            # Assert
            assert result is True
            mock_db.user.update.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_change_password_wrong_current(self, mock_user_object):
        """
        Test password change with wrong current password.
        
        Given: Incorrect current password
        When: change_password is called
        Then: Should raise ValidationException
        """
        with patch('app.services.user_service.db') as mock_db:
            # Setup
            mock_user_object.passwordHash = hash_password("password123")
            mock_db.user.find_unique = AsyncMock(return_value=mock_user_object)
            
            # Act & Assert
            with pytest.raises(ValidationException):
                await UserService.change_password(
                    "user-123", "wrongpassword", "newpassword123"
                )
    
    @pytest.mark.asyncio
    async def test_change_password_user_not_found(self):
        """
        Test password change for non-existent user.
        
        Given: Invalid user_id
        When: change_password is called
        Then: Should raise NotFoundException
        """
        with patch('app.services.user_service.db') as mock_db:
            # Setup
            mock_db.user.find_unique = AsyncMock(return_value=None)
            
            # Act & Assert
            with pytest.raises(NotFoundException):
                await UserService.change_password(
                    "nonexistent-id", "password123", "newpassword123"
                )
    
    @pytest.mark.asyncio
    async def test_deactivate_user_success(self, mock_user_object):
        """
        Test successful user deactivation.
        
        Given: Valid user_id
        When: deactivate_user is called
        Then: Should deactivate and return user
        """
        with patch('app.services.user_service.db') as mock_db:
            # Setup
            mock_user_object.isActive = False
            mock_user_object.fullName = "Test User"
            mock_user_object.createdAt = get_current_timestamp()
            mock_user_object.updatedAt = get_current_timestamp()
            mock_db.user.find_unique = AsyncMock(return_value=mock_user_object)
            mock_db.user.update = AsyncMock(return_value=mock_user_object)
            
            # Act
            result = await UserService.deactivate_user("user-123")
            
            # Assert
            assert result["isActive"] is False
            mock_db.user.update.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_get_preferences_success(self):
        """
        Test fetching user preferences.
        
        Given: Valid user_id
        When: get_preferences is called
        Then: Should return preferences
        """
        with patch('app.services.user_service.db') as mock_db:
            # Setup
            prefs = MagicMock(
                userid="user-123",
                emailreminders=True,
                blockeralerts=True,
                acknotifications=True,
                updatedat=get_current_timestamp()
            )
            mock_db.userpreferences.find_unique = AsyncMock(return_value=prefs)
            
            # Act
            result = await UserService.get_preferences("user-123")
            
            # Assert
            assert result["emailReminders"] is True
            assert result["blockerAlerts"] is True
    
    @pytest.mark.asyncio
    async def test_update_preferences_success(self):
        """
        Test updating user preferences.
        
        Given: Valid user_id and preferences
        When: update_preferences is called
        Then: Should update and return preferences
        """
        with patch('app.services.user_service.db') as mock_db:
            # Setup
            updated_prefs = MagicMock(
                userid="user-123",
                emailreminders=False,
                blockeralerts=True,
                acknotifications=True,
                updatedat=get_current_timestamp()
            )
            mock_db.userpreferences.find_unique = AsyncMock(return_value=MagicMock())
            mock_db.userpreferences.update = AsyncMock(return_value=updated_prefs)
            
            # Act
            result = await UserService.update_preferences(
                "user-123", email_reminders=False
            )
            
            # Assert
            assert result["emailReminders"] is False
            mock_db.userpreferences.update.assert_called_once()
