from typing import Optional, List, Dict, Any
from datetime import datetime
import json
from app.db.sqlite_client import PrismaStub
from app.utils.exceptions import NotFoundException, ConflictException, ValidationException, ForbiddenException
from app.utils.auth import hash_password, verify_password
from app.utils.common import generate_uuid

db = PrismaStub()


class UserService:
    """Service layer for user operations."""

    @staticmethod
    def _value(row: Any, *keys: str):
        for key in keys:
            if isinstance(row, dict) and key in row:
                return row[key]
            value = getattr(row, key, None)
            if value is not None:
                return value
        return None
    
    @staticmethod
    async def list_users(
        search: Optional[str] = None,
        role: Optional[str] = None,
        is_active: Optional[bool] = None,
        page: int = 1,
        limit: int = 25
    ) -> Dict[str, Any]:
        """
        List users (admin only).
        
        Args:
            search: Search by fullName or email
            role: Filter by role
            is_active: Filter by active status
            page: Page number
            limit: Items per page
            
        Returns:
            Paginated user list
        """
        # SQLite stub does not support count/order on model methods, so use raw SQL for stable pagination.
        where_sql = []
        params: List[Any] = []

        if is_active is not None:
            where_sql.append('"isActive" = ?')
            params.append(is_active)

        base_where = ""
        if where_sql:
            base_where = " WHERE " + " AND ".join(where_sql)

        count_row = db._db.execute_one(f'SELECT COUNT(*) AS total FROM "users"{base_where}', tuple(params))
        total = int(count_row["total"]) if count_row else 0

        skip = (page - 1) * limit
        users = db._db.execute(
            f'SELECT * FROM "users"{base_where} ORDER BY "createdAt" DESC LIMIT ? OFFSET ?',
            tuple(params + [limit, skip]),
        )

        # Filter by search and role in-memory for now
        filtered_users = []
        for user in users:
            full_name = UserService._value(user, "fullName", "fullname") or ""
            email_value = UserService._value(user, "email") or ""

            # Filter by search
            if search:
                search_value = search.lower()
                if search_value not in full_name.lower() and search_value not in email_value.lower():
                    continue
            
            # Filter by role
            if role:
                roles_raw = UserService._value(user, "roles")
                user_roles = json.loads(roles_raw) if roles_raw else []
                if role not in user_roles:
                    continue
            
            # Parse roles
            roles_raw = UserService._value(user, "roles")
            user_roles = json.loads(roles_raw) if roles_raw else []
            
            filtered_users.append({
                "id": UserService._value(user, "id"),
                "email": email_value,
                "fullName": full_name,
                "roles": user_roles,
                "isActive": UserService._value(user, "isActive", "isactive"),
                "avatarUrl": UserService._value(user, "avatarUrl", "avatarurl"),
                "lastLoginAt": UserService._value(user, "lastLoginAt", "lastloginat"),
                "createdAt": UserService._value(user, "createdAt", "createdat"),
                "updatedAt": UserService._value(user, "updatedAt", "updatedat"),
            })
        
        return {
            "total": total,
            "page": page,
            "limit": limit,
            "items": filtered_users[:limit]
        }
    
    @staticmethod
    async def create_user(
        full_name: str,
        email: str,
        password: str,
        roles: List[str]
    ) -> Dict[str, Any]:
        """
        Create a new user (admin only).
        
        Args:
            full_name: User's full name
            email: User's email
            password: User's password
            roles: List of roles
            
        Returns:
            Created user
            
        Raises:
            ConflictException: If email already exists
            ValidationException: If validation fails
        """
        normalized_email = email.lower().strip()

        # Validate email doesn't exist
        existing_user = await db.user.find_unique(where={"email": normalized_email})
        if existing_user:
            raise ConflictException(f"User with email {normalized_email} already exists")
        
        # Hash password
        hashed_password = hash_password(password)
        now = datetime.utcnow().isoformat() + "Z"
        user_id = generate_uuid()
        
        # Create user with roles as JSON
        user = await db.user.create(
            data={
                "id": user_id,
                "fullName": full_name,
                "email": normalized_email,
                "passwordHash": hashed_password,
                "roles": json.dumps(roles),
                "isActive": True,
                "createdAt": now,
                "updatedAt": now,
            }
        )

        # TODO: Audit log
        roles_raw = UserService._value(user, "roles")
        return {
            "id": UserService._value(user, "id"),
            "email": UserService._value(user, "email"),
            "fullName": UserService._value(user, "fullName", "fullname"),
            "roles": json.loads(roles_raw) if roles_raw else [],
            "isActive": UserService._value(user, "isActive", "isactive"),
            "createdAt": UserService._value(user, "createdAt", "createdat"),
            "updatedAt": UserService._value(user, "updatedAt", "updatedat"),
        }
    
    @staticmethod
    async def get_user(user_id: str) -> Dict[str, Any]:
        """
        Get user profile by ID.
        
        Args:
            user_id: User ID
            
        Returns:
            User object
            
        Raises:
            NotFoundException: If user not found
        """
        # Find user by ID
        user = await db.user.find_unique(where={"id": user_id})
        
        if not user:
            raise NotFoundException(f"User {user_id} not found")
        
        return {
            "id": user.id,
            "email": user.email,
            "fullName": UserService._value(user, "fullName", "fullname"),
            "roles": json.loads(user.roles) if user.roles else [],
            "isActive": UserService._value(user, "isActive", "isactive"),
            "avatarUrl": UserService._value(user, "avatarUrl", "avatarurl"),
            "lastLoginAt": UserService._value(user, "lastLoginAt", "lastloginat"),
            "createdAt": UserService._value(user, "createdAt", "createdat"),
            "updatedAt": UserService._value(user, "updatedAt", "updatedat"),
        }
    
    @staticmethod
    async def update_user(
        user_id: str,
        full_name: Optional[str] = None,
        email: Optional[str] = None,
        roles: Optional[List[str]] = None,
        is_active: Optional[bool] = None
    ) -> Dict[str, Any]:
        """
        Update user details (admin or self).
        
        Args:
            user_id: User ID
            full_name: Updated full name
            email: Updated email
            roles: Updated roles (admin only)
            is_active: Updated active status
            
        Returns:
            Updated user
            
        Raises:
            NotFoundException: If user not found
        """
        # Find user
        user = await db.user.find_unique(where={"id": user_id})
        
        if not user:
            raise NotFoundException(f"User {user_id} not found")
        
        # Build update data
        update_data = {}
        
        if full_name is not None:
            update_data["fullName"] = full_name

        if email is not None:
            normalized_email = email.lower().strip()
            existing = await db.user.find_unique(where={"email": normalized_email})
            if existing and existing.id != user_id:
                raise ConflictException(f"User with email {normalized_email} already exists")
            update_data["email"] = normalized_email
        
        if roles is not None:
            update_data["roles"] = json.dumps(roles)
        
        if is_active is not None:
            update_data["isActive"] = is_active
        
        # Update user
        updated_user = await db.user.update(
            where={"id": user_id},
            data=update_data
        )
        
        # TODO: Audit log

        full_name_value = getattr(updated_user, "fullName", None) or getattr(updated_user, "fullname", None)
        is_active_value = getattr(updated_user, "isActive", None)
        if is_active_value is None:
            is_active_value = getattr(updated_user, "isactive", None)
        avatar_url_value = getattr(updated_user, "avatarUrl", None) or getattr(updated_user, "avatarurl", None)
        last_login_value = getattr(updated_user, "lastLoginAt", None) or getattr(updated_user, "lastloginat", None)
        created_at_value = getattr(updated_user, "createdAt", None) or getattr(updated_user, "createdat", None)
        updated_at_value = getattr(updated_user, "updatedAt", None) or getattr(updated_user, "updatedat", None)
        
        return {
            "id": updated_user.id,
            "email": updated_user.email,
            "fullName": full_name_value,
            "roles": json.loads(updated_user.roles) if updated_user.roles else [],
            "isActive": is_active_value,
            "avatarUrl": avatar_url_value,
            "lastLoginAt": last_login_value,
            "createdAt": created_at_value,
            "updatedAt": updated_at_value
        }
    
    @staticmethod
    async def delete_user(user_id: str) -> bool:
        """
        Soft-delete user (admin only).
        
        Args:
            user_id: User ID
            
        Returns:
            True if successful
            
        Raises:
            NotFoundException: If user not found
        """
        # Find user
        user = await db.user.find_unique(where={"id": user_id})
        
        if not user:
            raise NotFoundException(f"User {user_id} not found")
        
        # Soft delete - just mark as inactive
        await db.user.update(
            where={"id": user_id},
            data={"isActive": False}
        )
        
        # TODO: Audit log
        
        return True
    
    @staticmethod
    async def deactivate_user(user_id: str) -> Dict[str, Any]:
        """
        Deactivate user.
        
        Args:
            user_id: User ID
            
        Returns:
            Updated user
            
        Raises:
            NotFoundException: If user not found
        """
        # Find user
        user = await db.user.find_unique(where={"id": user_id})
        
        if not user:
            raise NotFoundException(f"User {user_id} not found")
        
        # Set isActive = false
        updated_user = await db.user.update(
            where={"id": user_id},
            data={"isActive": False}
        )
        
        # TODO: Audit log
        
        return {
            "id": updated_user.id,
            "email": updated_user.email,
            "fullName": UserService._value(updated_user, "fullName", "fullname"),
            "roles": json.loads(updated_user.roles) if updated_user.roles else [],
            "isActive": UserService._value(updated_user, "isActive", "isactive"),
            "avatarUrl": UserService._value(updated_user, "avatarUrl", "avatarurl"),
            "createdAt": UserService._value(updated_user, "createdAt", "createdat"),
            "updatedAt": UserService._value(updated_user, "updatedAt", "updatedat"),
        }
    
    @staticmethod
    async def change_password(
        user_id: str,
        current_password: str,
        new_password: str
    ) -> bool:
        """
        Change user's password.
        
        Args:
            user_id: User ID
            current_password: Current password (for verification)
            new_password: New password
            
        Returns:
            True if successful
            
        Raises:
            NotFoundException: If user not found
            ValidationException: If current password incorrect
        """
        # Find user
        user = await db.user.find_unique(where={"id": user_id})
        
        if not user:
            raise NotFoundException(f"User {user_id} not found")
        
        # Verify current password
        if not verify_password(current_password, user.passwordHash):
            raise ValidationException("Current password is incorrect")
        
        # Hash and set new password
        hashed_password = hash_password(new_password)
        
        await db.user.update(
            where={"id": user_id},
            data={"passwordHash": hashed_password}
        )
        
        # TODO: Audit log
        
        return True
    
    @staticmethod
    async def upload_avatar(user_id: str, file_path: str) -> str:
        """
        Upload or update user avatar.
        
        Args:
            user_id: User ID
            file_path: Path to uploaded file
            
        Returns:
            Avatar URL
            
        Raises:
            NotFoundException: If user not found
        """
        # Find user
        user = await db.user.find_unique(where={"id": user_id})
        
        if not user:
            raise NotFoundException(f"User {user_id} not found")
        
        # TODO: Save file to storage (S3, Azure, etc.)
        # For now, generate a simple URL
        avatar_url = f"https://example.com/avatars/{user_id}.jpg"
        
        # Update avatarUrl
        await db.user.update(
            where={"id": user_id},
            data={"avatarUrl": avatar_url}
        )
        
        return avatar_url
    
    @staticmethod
    async def get_preferences(user_id: str) -> Dict[str, Any]:
        """
        Get notification preferences.
        
        Args:
            user_id: User ID
            
        Returns:
            User preferences
            
        Raises:
            NotFoundException: If user not found
        """
        # Find user preferences
        preferences = await db.userpreferences.find_unique(where={"userId": user_id})
        
        if not preferences:
            raise NotFoundException(f"Preferences for user {user_id} not found")
        
        return {
            "userId": preferences.userid,
            "emailReminders": preferences.emailreminders,
            "blockerAlerts": preferences.blockeralerts,
            "ackNotifications": preferences.acknotifications,
            "updatedAt": preferences.updatedat
        }
    
    @staticmethod
    async def update_preferences(
        user_id: str,
        email_reminders: Optional[bool] = None,
        blocker_alerts: Optional[bool] = None,
        ack_notifications: Optional[bool] = None
    ) -> Dict[str, Any]:
        """
        Update notification preferences.
        
        Args:
            user_id: User ID
            email_reminders: Email reminders preference
            blocker_alerts: Blocker alerts preference
            ack_notifications: Acknowledgment notifications preference
            
        Returns:
            Updated preferences
            
        Raises:
            NotFoundException: If user not found
        """
        # Find user preferences
        preferences = await db.userpreferences.find_unique(where={"userId": user_id})
        
        if not preferences:
            raise NotFoundException(f"Preferences for user {user_id} not found")
        
        # Build update data
        update_data = {}
        
        if email_reminders is not None:
            update_data["emailReminders"] = email_reminders
        
        if blocker_alerts is not None:
            update_data["blockerAlerts"] = blocker_alerts
        
        if ack_notifications is not None:
            update_data["ackNotifications"] = ack_notifications
        
        # Update preferences
        updated_preferences = await db.userpreferences.update(
            where={"userId": user_id},
            data=update_data
        )
        
        return {
            "userId": updated_preferences.userid,
            "emailReminders": updated_preferences.emailreminders,
            "blockerAlerts": updated_preferences.blockeralerts,
            "ackNotifications": updated_preferences.acknotifications,
            "updatedAt": updated_preferences.updatedat
        }
