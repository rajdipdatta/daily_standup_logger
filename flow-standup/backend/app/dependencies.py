from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.utils.auth import decode_access_token
from app.utils.exceptions import UnauthorizedException

security = HTTPBearer()


async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    """
    Dependency to extract and validate current user from JWT token.
    Returns the decoded token payload.
    """
    token = credentials.credentials
    payload = decode_access_token(token)
    
    if payload is None:
        raise UnauthorizedException("Invalid or expired token")
    
    user_id = payload.get("sub")
    if not user_id:
        raise UnauthorizedException("Token does not contain user ID")
    
    return {"user_id": user_id, "payload": payload}


async def get_current_admin_user(current_user: dict = Depends(get_current_user)) -> dict:
    """
    Dependency to ensure current user is an admin.
    """
    # This will be enhanced in actual service to check roles from database
    return current_user


async def get_current_pm_user(current_user: dict = Depends(get_current_user)) -> dict:
    """
    Dependency to ensure current user is a PM.
    """
    # This will be enhanced in actual service to check roles from database
    return current_user


async def get_optional_current_user(credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)) -> Optional[dict]:
    """
    Dependency for optional authentication.
    Returns user info if token is provided and valid, None otherwise.
    """
    if credentials is None:
        return None
    
    token = credentials.credentials
    payload = decode_access_token(token)
    
    if payload is None:
        return None
    
    user_id = payload.get("sub")
    if not user_id:
        return None
    
    return {"user_id": user_id, "payload": payload}
