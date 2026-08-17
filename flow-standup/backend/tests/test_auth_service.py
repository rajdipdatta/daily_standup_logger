import pytest
import json
from unittest.mock import AsyncMock, MagicMock, patch
from datetime import datetime, timedelta
from app.services.auth_service import AuthService
from app.utils.exceptions import UnauthorizedException, ValidationException, NotFoundException
from app.utils.auth import hash_password
from app.utils.common import get_current_timestamp


class TestAuthService:
    """Unit tests for AuthService."""
    
    @pytest.mark.asyncio
    async def test_authenticate_user_success(self, mock_user_object):
        """
        Test successful user authentication.
        
        Given: Valid email and password
        When: authenticate_user is called
        Then: Should return user_id and access_token
        """
        with patch('app.services.auth_service.db') as mock_db:
            # Setup
            mock_user_object.passwordHash = hash_password("password123")
            mock_user_object.fullName = "Test User"
            mock_db.user.find_unique = AsyncMock(return_value=mock_user_object)
            mock_db.user.update = AsyncMock(return_value=mock_user_object)
            
            # Act
            result = await AuthService.authenticate_user("test@example.com", "password123")
            
            # Assert
            assert "accessToken" in result
            assert result["user"]["id"] == "user-123"
            assert result["user"]["email"] == "test@example.com"
            mock_db.user.find_unique.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_authenticate_user_invalid_email(self):
        """
        Test authentication with invalid email.
        
        Given: Non-existent email
        When: authenticate_user is called
        Then: Should raise UnauthorizedException
        """
        with patch('app.services.auth_service.db') as mock_db:
            # Setup
            mock_db.user.find_unique = AsyncMock(return_value=None)
            
            # Act & Assert
            with pytest.raises(UnauthorizedException):
                await AuthService.authenticate_user("nonexistent@example.com", "password123")
    
    @pytest.mark.asyncio
    async def test_authenticate_user_invalid_password(self, mock_user_object):
        """
        Test authentication with incorrect password.
        
        Given: Valid email but wrong password
        When: authenticate_user is called
        Then: Should raise UnauthorizedException
        """
        with patch('app.services.auth_service.db') as mock_db:
            # Setup
            mock_user_object.fullName = "Test User"
            mock_db.user.find_unique = AsyncMock(return_value=mock_user_object)
            
            # Act & Assert
            with pytest.raises(UnauthorizedException):
                await AuthService.authenticate_user("test@example.com", "wrongpassword")
    
    @pytest.mark.asyncio
    async def test_authenticate_user_inactive(self, mock_user_object):
        """
        Test authentication with inactive user.
        
        Given: Valid credentials but user is inactive
        When: authenticate_user is called
        Then: Should raise UnauthorizedException
        """
        with patch('app.services.auth_service.db') as mock_db:
            # Setup
            mock_user_object.isactive = False
            mock_db.user.find_unique = AsyncMock(return_value=mock_user_object)
            
            # Act & Assert
            with pytest.raises(UnauthorizedException):
                await AuthService.authenticate_user("test@example.com", "password123")
    
    @pytest.mark.asyncio
    async def test_logout_user_success(self):
        """
        Test successful logout.
        
        Given: Valid user_id
        When: logout_user is called
        Then: Should return True
        """
        # Act
        result = await AuthService.logout_user("user-123")
        
        # Assert
        assert result is True
    
    @pytest.mark.asyncio
    async def test_request_password_reset_success(self, mock_user_object):
        """
        Test password reset request.
        
        Given: Valid email
        When: request_password_reset is called
        Then: Should return True (always)
        """
        with patch('app.services.auth_service.db') as mock_db:
            # Setup
            mock_user_object.fullName = "Test User"
            mock_db.user.find_unique = AsyncMock(return_value=mock_user_object)
            mock_db.passwordreset.create = AsyncMock(return_value=MagicMock())
            
            # Act
            result = await AuthService.request_password_reset("test@example.com")
            
            # Assert
            assert result is True
            mock_db.passwordreset.create.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_request_password_reset_nonexistent_user(self):
        """
        Test password reset request for non-existent user.
        
        Given: Non-existent email
        When: request_password_reset is called
        Then: Should still return True (security)
        """
        with patch('app.services.auth_service.db') as mock_db:
            # Setup
            mock_db.user.find_unique = AsyncMock(return_value=None)
            
            # Act
            result = await AuthService.request_password_reset("nonexistent@example.com")
            
            # Assert
            assert result is True
    
    @pytest.mark.asyncio
    async def test_reset_password_success(self):
        """
        Test password reset with valid token.
        
        Given: Valid reset token and new password
        When: reset_password is called
        Then: Should return True
        """
        with patch('app.services.auth_service.db') as mock_db:
            with patch('app.services.auth_service.verify_password_reset_token') as mock_verify:
                # Setup
                mock_verify.return_value = "user-123"
                mock_db.passwordreset.find_unique = AsyncMock(return_value=MagicMock(
                    id="reset-123",
                    expiresat=get_current_timestamp() + timedelta(hours=1)
                ))
                mock_db.user.update = AsyncMock(return_value=MagicMock())
                mock_db.passwordreset.delete = AsyncMock(return_value=MagicMock())
                
                # Act
                result = await AuthService.reset_password("valid-token", "newpassword123")
                
                # Assert
                assert result is True
                mock_db.user.update.assert_called_once()
                mock_db.passwordreset.delete.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_reset_password_invalid_token(self):
        """
        Test password reset with invalid token.
        
        Given: Invalid or expired token
        When: reset_password is called
        Then: Should raise ValidationException
        """
        with patch('app.services.auth_service.verify_password_reset_token') as mock_verify:
            # Setup
            mock_verify.return_value = None
            
            # Act & Assert
            with pytest.raises(ValidationException):
                await AuthService.reset_password("invalid-token", "newpassword123")
    
    @pytest.mark.asyncio
    async def test_get_current_user_success(self, mock_user_object):
        """
        Test fetching current user.
        
        Given: Valid user_id
        When: get_current_user is called
        Then: Should return user object
        """
        with patch('app.services.auth_service.db') as mock_db:
            # Setup
            mock_user_object.fullName = "Test User"
            mock_db.user.find_unique = AsyncMock(return_value=mock_user_object)
            
            # Act
            result = await AuthService.get_current_user("user-123")
            
            # Assert
            assert result["id"] == "user-123"
            assert result["email"] == "test@example.com"
            assert result["fullName"] == "Test User"
    
    @pytest.mark.asyncio
    async def test_get_current_user_not_found(self):
        """
        Test fetching non-existent user.
        
        Given: Invalid user_id
        When: get_current_user is called
        Then: Should raise NotFoundException
        """
        with patch('app.services.auth_service.db') as mock_db:
            # Setup
            mock_db.user.find_unique = AsyncMock(return_value=None)
            
            # Act & Assert
            with pytest.raises(NotFoundException):
                await AuthService.get_current_user("nonexistent-id")

