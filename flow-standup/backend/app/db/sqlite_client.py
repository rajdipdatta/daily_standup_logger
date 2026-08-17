"""SQLite3-based database client wrapper for Prisma compatibility."""

import sqlite3
import json
from typing import Optional, List, Dict, Any
from contextlib import contextmanager
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


class DotDict(dict):
    """Dictionary that supports both dict and attribute access."""
    
    def __getattr__(self, name):
        try:
            return self[name]
        except KeyError:
            raise AttributeError(f"No attribute '{name}'")
    
    def __setattr__(self, name, value):
        self[name] = value
    
    def __delattr__(self, name):
        try:
            del self[name]
        except KeyError:
            raise AttributeError(f"No attribute '{name}'")


class SQLiteClient:
    """SQLite database client that provides Prisma-like interface."""
    
    def __init__(self, db_path: str = "prisma/dev.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        
    @contextmanager
    def _get_connection(self):
        """Context manager for database connections."""
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()
    
    def execute(self, query: str, params: tuple = ()) -> List[Dict]:
        """Execute a query and return results as list of dicts."""
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query, params)
                conn.commit()
                
                # For SELECT queries
                if query.strip().upper().startswith('SELECT'):
                    rows = cursor.fetchall()
                    return [DotDict(dict(row)) for row in rows]
                return []
        except Exception as e:
            logger.error(f"Database error: {e}")
            raise
    
    def execute_one(self, query: str, params: tuple = ()) -> Optional[Dict]:
        """Execute a query and return first result."""
        results = self.execute(query, params)
        return results[0] if results else None
    
    async def connect(self):
        """Async connect (no-op for SQLite)."""
        return self
    
    async def disconnect(self):
        """Async disconnect (no-op for SQLite)."""
        return None


class UserModel:
    """User model for SQLite."""
    
    def __init__(self, db: SQLiteClient):
        self.db = db
    
    async def find_unique(self, where: Dict[str, Any]) -> Optional[Dict]:
        """Find a unique user by criteria."""
        if "email" in where:
            query = 'SELECT * FROM "users" WHERE "email" = ?'
            return self.db.execute_one(query, (where["email"],))
        elif "id" in where:
            query = 'SELECT * FROM "users" WHERE "id" = ?'
            return self.db.execute_one(query, (where["id"],))
        return None
    
    async def find_many(self, where: Optional[Dict] = None, skip: int = 0, take: int = 10) -> List[Dict]:
        """Find multiple users."""
        query = 'SELECT * FROM "users"'
        params = []
        
        if where:
            conditions = []
            for key, value in where.items():
                conditions.append(f'"{key}" = ?')
                params.append(value)
            if conditions:
                query += " WHERE " + " AND ".join(conditions)
        
        query += f" LIMIT ? OFFSET ?"
        params.extend([take, skip])
        
        return self.db.execute(query, tuple(params))
    
    async def create(self, data: Dict[str, Any]) -> Dict:
        """Create a new user."""
        columns = list(data.keys())
        values = list(data.values())
        placeholders = ",".join(["?"] * len(columns))
        quoted_columns = ",".join([f'"{col}"' for col in columns])
        
        query = f'INSERT INTO "users" ({quoted_columns}) VALUES ({placeholders})'
        self.db.execute(query, tuple(values))
        
        # Return the created user
        return await self.find_unique({"id": data.get("id")})
    
    async def update(self, where: Dict[str, Any], data: Dict[str, Any]) -> Dict:
        """Update a user."""
        set_clause = ", ".join([f'"{k}" = ?' for k in data.keys()])
        where_clause = " AND ".join([f'"{k}" = ?' for k in where.keys()])
        
        query = f'UPDATE "users" SET {set_clause} WHERE {where_clause}'
        params = list(data.values()) + list(where.values())
        
        self.db.execute(query, tuple(params))
        return await self.find_unique(where)
    
    async def delete(self, where: Dict[str, Any]) -> Dict:
        """Delete a user."""
        user = await self.find_unique(where)
        if user:
            where_clause = " AND ".join([f'"{k}" = ?' for k in where.keys()])
            query = f'DELETE FROM "users" WHERE {where_clause}'
            self.db.execute(query, tuple(where.values()))
        return user or {}


class ProjectModel:
    """Project model for SQLite."""
    
    def __init__(self, db: SQLiteClient):
        self.db = db
    
    async def find_unique(self, where: Dict[str, Any]) -> Optional[Dict]:
        """Find a unique project."""
        if "id" in where:
            query = 'SELECT * FROM "projects" WHERE "id" = ?'
            return self.db.execute_one(query, (where["id"],))
        return None
    
    async def find_many(self, where: Optional[Dict] = None, skip: int = 0, take: int = 10) -> List[Dict]:
        """Find multiple projects."""
        query = 'SELECT * FROM "projects"'
        params = []
        
        if where:
            conditions = []
            for key, value in where.items():
                conditions.append(f'"{key}" = ?')
                params.append(value)
            if conditions:
                query += " WHERE " + " AND ".join(conditions)
        
        query += f" LIMIT ? OFFSET ?"
        params.extend([take, skip])
        
        return self.db.execute(query, tuple(params))
    
    async def create(self, data: Dict[str, Any]) -> Dict:
        """Create a new project."""
        columns = list(data.keys())
        values = list(data.values())
        placeholders = ",".join(["?"] * len(columns))
        quoted_columns = ",".join([f'"{col}"' for col in columns])
        
        query = f'INSERT INTO "projects" ({quoted_columns}) VALUES ({placeholders})'
        self.db.execute(query, tuple(values))
        
        return await self.find_unique({"id": data.get("id")})
    
    async def update(self, where: Dict[str, Any], data: Dict[str, Any]) -> Dict:
        """Update a project."""
        set_clause = ", ".join([f'"{k}" = ?' for k in data.keys()])
        where_clause = " AND ".join([f'"{k}" = ?' for k in where.keys()])
        
        query = f'UPDATE "projects" SET {set_clause} WHERE {where_clause}'
        params = list(data.values()) + list(where.values())
        
        self.db.execute(query, tuple(params))
        return await self.find_unique(where)
    
    async def delete(self, where: Dict[str, Any]) -> Dict:
        """Delete a project."""
        project = await self.find_unique(where)
        if project:
            where_clause = " AND ".join([f'"{k}" = ?' for k in where.keys()])
            query = f'DELETE FROM "projects" WHERE {where_clause}'
            self.db.execute(query, tuple(where.values()))
        return project or {}


class StandupModel:
    """Standup model for SQLite."""
    
    def __init__(self, db: SQLiteClient):
        self.db = db
    
    async def find_unique(self, where: Dict[str, Any]) -> Optional[Dict]:
        """Find a unique standup."""
        if "id" in where:
            query = 'SELECT * FROM "standups" WHERE "id" = ?'
            return self.db.execute_one(query, (where["id"],))
        return None
    
    async def find_many(self, where: Optional[Dict] = None, skip: int = 0, take: int = 10) -> List[Dict]:
        """Find multiple standups."""
        query = 'SELECT * FROM "standups"'
        params = []
        
        if where:
            conditions = []
            for key, value in where.items():
                conditions.append(f'"{key}" = ?')
                params.append(value)
            if conditions:
                query += " WHERE " + " AND ".join(conditions)
        
        query += f" LIMIT ? OFFSET ?"
        params.extend([take, skip])
        
        return self.db.execute(query, tuple(params))
    
    async def create(self, data: Dict[str, Any]) -> Dict:
        """Create a new standup."""
        columns = list(data.keys())
        values = list(data.values())
        placeholders = ",".join(["?"] * len(columns))
        quoted_columns = ",".join([f'"{col}"' for col in columns])
        
        query = f'INSERT INTO "standups" ({quoted_columns}) VALUES ({placeholders})'
        self.db.execute(query, tuple(values))
        
        return await self.find_unique({"id": data.get("id")})
    
    async def update(self, where: Dict[str, Any], data: Dict[str, Any]) -> Dict:
        """Update a standup."""
        set_clause = ", ".join([f'"{k}" = ?' for k in data.keys()])
        where_clause = " AND ".join([f'"{k}" = ?' for k in where.keys()])
        
        query = f'UPDATE "standups" SET {set_clause} WHERE {where_clause}'
        params = list(data.values()) + list(where.values())
        
        self.db.execute(query, tuple(params))
        return await self.find_unique(where)
    
    async def delete(self, where: Dict[str, Any]) -> Dict:
        """Delete a standup."""
        standup = await self.find_unique(where)
        if standup:
            where_clause = " AND ".join([f'"{k}" = ?' for k in where.keys()])
            query = f'DELETE FROM "standups" WHERE {where_clause}'
            self.db.execute(query, tuple(where.values()))
        return standup or {}


class PrismaStub:
    """Stub object that mimics Prisma interface using SQLite backend."""
    
    def __init__(self, db_path: str = "prisma/dev.db"):
        self._db = SQLiteClient(db_path)
        self.user = UserModel(self._db)
        self.project = ProjectModel(self._db)
        self.standup = StandupModel(self._db)
    
    async def connect(self):
        """Connect to database."""
        return await self._db.connect()
    
    async def disconnect(self):
        """Disconnect from database."""
        return await self._db.disconnect()


# Export for use in app
Prisma = PrismaStub
