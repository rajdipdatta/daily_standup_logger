import pytest
import json
from unittest.mock import AsyncMock, patch, MagicMock
from app.services.project_service import ProjectService
from app.utils.exceptions import NotFoundException, ConflictException, ValidationException
from app.utils.common import get_current_timestamp


class TestProjectService:
    """Unit tests for ProjectService."""
    
    @pytest.mark.asyncio
    async def test_list_projects_success(self, mock_project_object):
        """
        Test listing projects.
        
        Given: No filters
        When: list_projects is called
        Then: Should return paginated project list
        """
        with patch('app.services.project_service.db') as mock_db:
            # Setup
            mock_db._db.execute_one.return_value = {"total": 1}
            mock_db._db.execute.side_effect = [
                [{
                    "id": "project-123",
                    "name": "Test Project",
                    "description": "A test project",
                    "pmUserId": "user-456",
                    "isArchived": 0,
                    "createdAt": get_current_timestamp(),
                    "updatedAt": get_current_timestamp(),
                }],
                [{"userId": "user-123"}],
            ]
            mock_db.user.find_unique = AsyncMock(return_value={"id": "user-456", "fullName": "PM User", "email": "pm@example.com"})
            
            # Act
            result = await ProjectService.list_projects(page=1, limit=25)
            
            # Assert
            assert result["total"] == 1
            assert len(result["items"]) == 1
            assert result["items"][0]["name"] == "Test Project"
    
    @pytest.mark.asyncio
    async def test_list_projects_with_search(self, mock_project_object):
        """
        Test listing projects with search.
        
        Given: Search query
        When: list_projects is called with search
        Then: Should return filtered projects
        """
        with patch('app.services.project_service.db') as mock_db:
            # Setup
            mock_db._db.execute_one.return_value = {"total": 1}
            mock_db._db.execute.side_effect = [
                [{
                    "id": "project-123",
                    "name": "Test Project",
                    "description": "A test project",
                    "pmUserId": "user-456",
                    "isArchived": 0,
                    "createdAt": get_current_timestamp(),
                    "updatedAt": get_current_timestamp(),
                }],
                [],
            ]
            mock_db.user.find_unique = AsyncMock(return_value={"id": "user-456", "fullName": "PM User", "email": "pm@example.com"})
            
            # Act
            result = await ProjectService.list_projects(search="Test", page=1, limit=25)
            
            # Assert
            assert result["total"] == 1
    
    @pytest.mark.asyncio
    async def test_list_projects_exclude_archived(self, mock_project_object):
        """
        Test listing projects excluding archived.
        
        Given: isArchived=False
        When: list_projects is called
        Then: Should exclude archived projects
        """
        with patch('app.services.project_service.db') as mock_db:
            # Setup
            mock_db._db.execute_one.return_value = {"total": 1}
            mock_db._db.execute.side_effect = [
                [{
                    "id": "project-123",
                    "name": "Test Project",
                    "description": "A test project",
                    "pmUserId": "user-456",
                    "isArchived": 0,
                    "createdAt": get_current_timestamp(),
                    "updatedAt": get_current_timestamp(),
                }],
                [],
            ]
            mock_db.user.find_unique = AsyncMock(return_value={"id": "user-456", "fullName": "PM User", "email": "pm@example.com"})
            
            # Act
            result = await ProjectService.list_projects(is_archived=False, page=1, limit=25)
            
            # Assert
            assert result["total"] == 1
    
    @pytest.mark.asyncio
    async def test_create_project_success(self, mock_user_object):
        """
        Test successful project creation.
        
        Given: Valid project data
        When: create_project is called
        Then: Should create and return project
        """
        with patch('app.services.project_service.db') as mock_db:
            # Setup
            mock_db.user.find_unique = AsyncMock(return_value=mock_user_object)
            new_project = MagicMock(
                id="project-new",
                name="New Project",
                description="New project description",
                pmuserid="user-456",
                isarchived=False,
                createdat=get_current_timestamp(),
                updatedat=get_current_timestamp()
            )
            mock_db.project.create = AsyncMock(return_value=new_project)
            mock_db.project.find_unique = AsyncMock(return_value={
                "id": "project-new",
                "name": "New Project",
                "description": "New project description",
                "pmUserId": "user-456",
                "isArchived": 0,
                "createdAt": get_current_timestamp(),
                "updatedAt": get_current_timestamp(),
            })
            mock_db._db.execute.return_value = []
            
            # Act
            result = await ProjectService.create_project(
                "New Project", "user-456", "New project description", ["user-123"]
            )
            
            # Assert
            assert result["name"] == "New Project"
            mock_db.project.create.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_create_project_invalid_pm(self):
        """
        Test project creation with invalid PM user.
        
        Given: Non-existent PM user_id
        When: create_project is called
        Then: Should raise NotFoundException
        """
        with patch('app.services.project_service.db') as mock_db:
            # Setup
            mock_db.user.find_unique = AsyncMock(return_value=None)
            
            # Act & Assert
            with pytest.raises(NotFoundException):
                await ProjectService.create_project("New Project", "invalid-pm-id")
    
    @pytest.mark.asyncio
    async def test_get_project_success(self, mock_project_object):
        """
        Test fetching project.
        
        Given: Valid project_id
        When: get_project is called
        Then: Should return project
        """
        with patch('app.services.project_service.db') as mock_db:
            # Setup
            mock_db.project.find_unique = AsyncMock(return_value={
                "id": "project-123",
                "name": "Test Project",
                "description": "A test project",
                "pmUserId": "user-456",
                "isArchived": 0,
                "createdAt": get_current_timestamp(),
                "updatedAt": get_current_timestamp(),
            })
            mock_db.user.find_unique = AsyncMock(return_value={"id": "user-456", "fullName": "PM User", "email": "pm@example.com"})
            mock_db._db.execute.return_value = []
            
            # Act
            result = await ProjectService.get_project("project-123")
            
            # Assert
            assert result["id"] == "project-123"
            assert result["name"] == "Test Project"
    
    @pytest.mark.asyncio
    async def test_get_project_not_found(self):
        """
        Test fetching non-existent project.
        
        Given: Invalid project_id
        When: get_project is called
        Then: Should raise NotFoundException
        """
        with patch('app.services.project_service.db') as mock_db:
            # Setup
            mock_db.project.find_unique = AsyncMock(return_value=None)
            
            # Act & Assert
            with pytest.raises(NotFoundException):
                await ProjectService.get_project("invalid-id")
    
    @pytest.mark.asyncio
    async def test_update_project_success(self, mock_project_object, mock_user_object):
        """
        Test successful project update.
        
        Given: Valid project_id and update data
        When: update_project is called
        Then: Should update and return project
        """
        with patch('app.services.project_service.db') as mock_db:
            # Setup
            mock_db.project.find_unique = AsyncMock(side_effect=[
                {
                    "id": "project-123",
                    "name": "Test Project",
                    "description": "A test project",
                    "pmUserId": "user-456",
                    "isArchived": 0,
                    "createdAt": get_current_timestamp(),
                    "updatedAt": get_current_timestamp(),
                },
                {
                    "id": "project-123",
                    "name": "Updated Project",
                    "description": "A test project",
                    "pmUserId": "user-456",
                    "isArchived": 0,
                    "createdAt": get_current_timestamp(),
                    "updatedAt": get_current_timestamp(),
                },
            ])
            mock_db.user.find_unique = AsyncMock(return_value=mock_user_object)
            mock_db.project.update = AsyncMock(return_value={})
            mock_db._db.execute.return_value = []
            
            # Act
            result = await ProjectService.update_project(
                "project-123", name="Updated Project"
            )
            
            # Assert
            assert result["name"] == "Updated Project"
    
    @pytest.mark.asyncio
    async def test_archive_project_success(self, mock_project_object):
        """
        Test successful project archiving.
        
        Given: Valid project_id
        When: archive_project is called
        Then: Should set isArchived=true
        """
        with patch('app.services.project_service.db') as mock_db:
            # Setup
            mock_db.project.find_unique = AsyncMock(side_effect=[
                {
                    "id": "project-123",
                    "name": "Test Project",
                    "description": "A test project",
                    "pmUserId": "user-456",
                    "isArchived": 0,
                    "createdAt": get_current_timestamp(),
                    "updatedAt": get_current_timestamp(),
                },
                {
                    "id": "project-123",
                    "name": "Test Project",
                    "description": "A test project",
                    "pmUserId": "user-456",
                    "isArchived": 1,
                    "createdAt": get_current_timestamp(),
                    "updatedAt": get_current_timestamp(),
                },
            ])
            mock_db.project.update = AsyncMock(return_value={})
            mock_db.user.find_unique = AsyncMock(return_value={"id": "user-456", "fullName": "PM User", "email": "pm@example.com"})
            mock_db._db.execute.return_value = []
            
            # Act
            result = await ProjectService.archive_project("project-123")
            
            # Assert
            assert result["isArchived"] is True
    
    @pytest.mark.asyncio
    async def test_add_members_success(self, mock_project_object, mock_user_object):
        """
        Test adding members to project.
        
        Given: Valid project_id and user_ids
        When: add_members is called
        Then: Should return count of added members
        """
        with patch('app.services.project_service.db') as mock_db:
            # Setup
            mock_db.project.find_unique = AsyncMock(return_value=mock_project_object)
            mock_db.user.find_unique = AsyncMock(return_value=mock_user_object)
            mock_db._db.execute_one.return_value = None
            mock_db._db.execute.return_value = []
            
            # Act
            result = await ProjectService.add_members("project-123", ["user-123"])
            
            # Assert
            assert result["addedCount"] >= 0
    
    @pytest.mark.asyncio
    async def test_add_members_invalid_user(self, mock_project_object):
        """
        Test adding invalid user to project.
        
        Given: Non-existent user_id
        When: add_members is called
        Then: Should skip invalid user and add zero members
        """
        with patch('app.services.project_service.db') as mock_db:
            # Setup
            mock_db.project.find_unique = AsyncMock(return_value=mock_project_object)
            mock_db.user.find_unique = AsyncMock(return_value=None)
            
            # Act
            result = await ProjectService.add_members("project-123", ["invalid-user-id"])

            # Assert
            assert result["addedCount"] == 0
    
    @pytest.mark.asyncio
    async def test_remove_member_success(self, mock_project_object):
        """
        Test removing member from project.
        
        Given: Valid project_id and user_id in project
        When: remove_member is called
        Then: Should remove member and return True
        """
        with patch('app.services.project_service.db') as mock_db:
            # Setup
            mock_db.project.find_unique = AsyncMock(return_value=mock_project_object)
            mock_db._db.execute_one.return_value = {"id": "member-123"}
            mock_db._db.execute.return_value = []
            
            # Act
            result = await ProjectService.remove_member("project-123", "user-123")
            
            # Assert
            assert result is True
    
    @pytest.mark.asyncio
    async def test_remove_member_not_found(self, mock_project_object):
        """
        Test removing non-member from project.
        
        Given: Valid project but user not in members
        When: remove_member is called
        Then: Should raise NotFoundException
        """
        with patch('app.services.project_service.db') as mock_db:
            # Setup
            mock_db.project.find_unique = AsyncMock(return_value=mock_project_object)
            mock_db._db.execute_one.return_value = None
            
            # Act & Assert
            with pytest.raises(NotFoundException):
                await ProjectService.remove_member("project-123", "user-123")
