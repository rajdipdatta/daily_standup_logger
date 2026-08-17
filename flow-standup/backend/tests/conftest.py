import pytest
import json
from unittest.mock import AsyncMock, MagicMock, patch
from datetime import datetime, timedelta
from app.utils.auth import create_access_token, hash_password
from app.utils.common import get_current_timestamp


@pytest.fixture
def event_loop():
    """Create an instance of the default event loop for each test case."""
    import asyncio
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def mock_db():
    """Mock Prisma database client for all tests."""
    db = AsyncMock()
    
    # Setup default mock returns
    db.user = AsyncMock()
    db.userpreferences = AsyncMock()
    db.passwordreset = AsyncMock()
    db.project = AsyncMock()
    db.projectmember = AsyncMock()
    db.standup = AsyncMock()
    db.pmnote = AsyncMock()
    db.notification = AsyncMock()
    db.auditlog = AsyncMock()
    db.systemsettings = AsyncMock()
    
    return db


@pytest.fixture
def mock_user_object():
    """Create a mock user object."""
    return MagicMock(
        id="user-123",
        email="test@example.com",
        fullname="Test User",
        passwordhash=hash_password("password123"),
        roles=json.dumps(["developer"]),
        isactive=True,
        avatarurl=None,
        lastloginat=None,
        createdat=get_current_timestamp(),
        updatedat=get_current_timestamp()
    )


@pytest.fixture
def mock_admin_user_object():
    """Create a mock admin user object."""
    return MagicMock(
        id="admin-123",
        email="admin@example.com",
        fullname="Admin User",
        passwordhash=hash_password("adminpass123"),
        roles=json.dumps(["admin"]),
        isactive=True,
        avatarurl=None,
        lastloginat=None,
        createdat=get_current_timestamp(),
        updatedat=get_current_timestamp()
    )


@pytest.fixture
def mock_project_object():
    """Create a mock project object."""
    return MagicMock(
        id="project-123",
        name="Test Project",
        description="A test project",
        pmuserid="user-456",
        isarchived=False,
        createdat=get_current_timestamp(),
        updatedat=get_current_timestamp()
    )


@pytest.fixture
def mock_standup_object():
    """Create a mock standup object."""
    now = get_current_timestamp()
    return MagicMock(
        id="standup-123",
        userid="user-123",
        projectid="project-123",
        completedyesterday="Fixed auth bug",
        workingtoday="Working on tests",
        blockers=None,
        hasblocker=False,
        blockerresolved=False,
        blockeracknowledged=False,
        submittedat=now,
        editedat=None,
        editwindowexpiresat=now + timedelta(hours=2),
        createdat=now,
        updatedat=now
    )


@pytest.fixture
async def authenticated_user(mock_user_object):
    """
    Fixture providing authenticated user context.
    
    Returns:
        Dict with user_id and token
    """
    token = create_access_token(
        data={"sub": mock_user_object.id, "email": mock_user_object.email}
    )
    return {
        "user_id": mock_user_object.id,
        "token": token,
        "user": mock_user_object
    }


@pytest.fixture
async def admin_user(mock_admin_user_object):
    """
    Fixture providing admin user context.
    
    Returns:
        Dict with admin user_id and token
    """
    token = create_access_token(
        data={"sub": mock_admin_user_object.id, "email": mock_admin_user_object.email}
    )
    return {
        "user_id": mock_admin_user_object.id,
        "token": token,
        "user": mock_admin_user_object
    }
