from typing import Optional, Dict, Any
from datetime import datetime, timedelta
import json
import logging
from app.utils.exceptions import (
    NotFoundException, ValidationException, ConflictException, 
    ForbiddenException, UnauthorizedException
)
from app.utils.auth import hash_password, verify_password, create_access_token, create_password_reset_token, verify_password_reset_token
from app.config import get_settings
from app.utils.common import generate_uuid, get_current_timestamp
from app.db.sqlite_client import PrismaStub

logger = logging.getLogger(__name__)

settings = get_settings()

# Initialize db client using SQLite backend
db = PrismaStub()


class AuthService:
    """Service layer for authentication operations."""

    @staticmethod
    def _value(row: Dict[str, Any], *keys: str):
        for key in keys:
            if isinstance(row, dict) and key in row:
                return row[key]
            value = getattr(row, key, None)
            if value is not None:
                return value
        return None
    
    @staticmethod
    async def authenticate_user(email: str, password: str) -> Dict[str, Any]:
        """
        Authenticate user with email and password.
        
        Returns:
            Dict with user_id and access_token on success
            
        Raises:
            UnauthorizedException: If credentials are invalid
        """
        # Find user by email
        user = await db.user.find_unique(where={"email": email})
        
        password_hash = AuthService._value(user, "passwordHash", "passwordhash") if user else None
        if not user or not password_hash or not verify_password(password, password_hash):
            raise UnauthorizedException("Invalid email or password")
        
        if not bool(AuthService._value(user, "isActive", "isactive")):
            raise UnauthorizedException("User account is inactive")
        
        # Update lastLoginAt
        await db.user.update(
            where={"id": user.id},
            data={"lastLoginAt": get_current_timestamp()}
        )
        
        # Generate JWT token
        access_token = create_access_token(
            data={"sub": user.id, "email": user.email}
        )
        
        # Parse roles from JSON string
        roles = json.loads(user.roles) if user.roles else []
        
        return {
            "accessToken": access_token,
            "user": {
                "id": user.id,
                "email": user.email,
                "fullName": AuthService._value(user, "fullName", "fullname"),
                "roles": roles,
                "isActive": bool(AuthService._value(user, "isActive", "isactive")),
                "avatarUrl": AuthService._value(user, "avatarUrl", "avatarurl"),
                "lastLoginAt": AuthService._value(user, "lastLoginAt", "lastloginat"),
                "createdAt": AuthService._value(user, "createdAt", "createdat"),
                "updatedAt": AuthService._value(user, "updatedAt", "updatedat"),
            }
        }
    
    @staticmethod
    async def logout_user(user_id: str) -> bool:
        """
        Logout user by invalidating session.
        
        Returns:
            True if successful
        """
        # For now, logout is stateless with JWT - just return True
        # If implementing token blacklist, add token to blacklist here
        return True
    
    @staticmethod
    async def request_password_reset(email: str) -> bool:
        """
        Request a password reset email.
        
        Args:
            email: User email address
            
        Returns:
            True (always returns True for security reasons - no enumeration)
            
        Raises:
            ValidationException: If email is invalid
        """
        # Find user by email (but don't indicate if not found)
        user = await db.user.find_unique(where={"email": email})
        
        if user:
            # Generate reset token
            reset_token = create_password_reset_token(user.id)
            
            # Save token to database
            expires_at = get_current_timestamp() + timedelta(
                hours=settings.RESET_TOKEN_EXPIRATION_HOURS
            )
            
            await db.passwordreset.create(
                data={
                    "userId": user.id,
                    "token": reset_token,
                    "expiresAt": expires_at
                }
            )
            
            # TODO: Send email with reset token
            # email_service.send_password_reset_email(user.email, reset_token)
        
        # Always return True for security (no enumeration)
        return True
    
    @staticmethod
    async def reset_password(token: str, new_password: str) -> bool:
        """
        Reset password using reset token.
        
        Args:
            token: Password reset token
            new_password: New password
            
        Returns:
            True if successful
            
        Raises:
            ValidationException: If token is invalid/expired
        """
        # Verify reset token
        user_id = verify_password_reset_token(token)
        
        if not user_id:
            raise ValidationException("Invalid or expired password reset token")
        
        # Check token exists in database and is not expired
        password_reset = await db.passwordreset.find_unique(where={"token": token})
        
        if not password_reset or password_reset.expiresat < get_current_timestamp():
            raise ValidationException("Invalid or expired password reset token")
        
        # Hash new password
        hashed_password = hash_password(new_password)
        
        # Update user password
        await db.user.update(
            where={"id": user_id},
            data={"passwordHash": hashed_password}
        )
        
        # Delete reset token
        await db.passwordreset.delete(where={"id": password_reset.id})
        
        return True
    
    @staticmethod
    async def get_current_user(user_id: str) -> Dict[str, Any]:
        """
        Get current authenticated user details.
        
        Args:
            user_id: User ID from token
            
        Returns:
            User object
            
        Raises:
            NotFoundException: If user not found
        """
        # Find user by ID
        user = await db.user.find_unique(where={"id": user_id})
        
        if not user:
            raise NotFoundException("User not found")
        
        # Parse roles from JSON string
        roles = json.loads(user.roles) if user.roles else []
        
        return {
            "id": user.id,
            "email": user.email,
            "fullName": AuthService._value(user, "fullName", "fullname"),
            "roles": roles,
            "isActive": bool(AuthService._value(user, "isActive", "isactive")),
            "avatarUrl": AuthService._value(user, "avatarUrl", "avatarurl"),
            "lastLoginAt": AuthService._value(user, "lastLoginAt", "lastloginat"),
            "createdAt": AuthService._value(user, "createdAt", "createdat"),
            "updatedAt": AuthService._value(user, "updatedAt", "updatedat"),
        }
