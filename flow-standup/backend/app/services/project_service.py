from datetime import datetime
from typing import Optional, List, Dict, Any
from app.db.sqlite_client import PrismaStub
from app.utils.exceptions import NotFoundException
from app.utils.common import generate_uuid

db = PrismaStub()


def _row_get(row: Dict[str, Any], *keys: str):
    for key in keys:
        if key in row:
            return row[key]
    return None


class ProjectService:
    """Service layer for project operations."""

    @staticmethod
    async def _get_member_ids(project_id: str) -> List[str]:
        rows = db._db.execute(
            'SELECT "userId" FROM "project_members" WHERE "projectId" = ?',
            (project_id,),
        )
        return [r["userId"] for r in rows]

    @staticmethod
    async def list_projects(
        search: Optional[str] = None,
        is_archived: Optional[bool] = False,
        page: int = 1,
        limit: int = 25,
    ) -> Dict[str, Any]:
        where_parts: List[str] = []
        params: List[Any] = []

        if is_archived is not None:
            where_parts.append('"isArchived" = ?')
            params.append(1 if is_archived else 0)

        if search:
            where_parts.append('LOWER("name") LIKE ?')
            params.append(f"%{search.lower()}%")

        where_sql = ""
        if where_parts:
            where_sql = " WHERE " + " AND ".join(where_parts)

        skip = (page - 1) * limit

        count_row = db._db.execute_one(
            f'SELECT COUNT(*) AS total FROM "projects"{where_sql}',
            tuple(params),
        )
        total = int(count_row["total"]) if count_row else 0

        rows = db._db.execute(
            f'SELECT * FROM "projects"{where_sql} ORDER BY "createdAt" DESC LIMIT ? OFFSET ?',
            tuple(params + [limit, skip]),
        )

        items: List[Dict[str, Any]] = []
        for project in rows:
            pm_user_id = _row_get(project, "pmUserId", "pmuserid")
            pm_user = await db.user.find_unique(where={"id": pm_user_id}) if pm_user_id else None
            member_ids = await ProjectService._get_member_ids(project["id"])
            items.append(
                {
                    "id": project["id"],
                    "name": project["name"],
                    "description": project.get("description"),
                    "pmUserId": pm_user_id,
                    "pmUser": {
                        "id": pm_user["id"],
                        "fullName": _row_get(pm_user, "fullName", "fullname"),
                        "email": pm_user["email"],
                    }
                    if pm_user
                    else None,
                    "members": member_ids,
                    "memberCount": len(member_ids),
                    "isArchived": bool(_row_get(project, "isArchived", "isarchived")),
                    "createdAt": _row_get(project, "createdAt", "createdat"),
                    "updatedAt": _row_get(project, "updatedAt", "updatedat"),
                }
            )

        return {
            "total": total,
            "page": page,
            "limit": limit,
            "items": items,
        }

    @staticmethod
    async def create_project(
        name: str,
        pm_user_id: str,
        description: Optional[str] = None,
        member_ids: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        pm_user = await db.user.find_unique(where={"id": pm_user_id})
        if not pm_user:
            raise NotFoundException(f"PM user {pm_user_id} not found")

        now = datetime.utcnow().isoformat()
        project_id = generate_uuid()
        await db.project.create(
            data={
                "id": project_id,
                "name": name,
                "description": description,
                "pmUserId": pm_user_id,
                "isArchived": False,
                "createdAt": now,
                "updatedAt": now,
            }
        )

        if member_ids:
            for user_id in member_ids:
                user = await db.user.find_unique(where={"id": user_id})
                if not user:
                    continue
                existing = db._db.execute_one(
                    'SELECT "id" FROM "project_members" WHERE "projectId" = ? AND "userId" = ?',
                    (project_id, user_id),
                )
                if existing:
                    continue
                db._db.execute(
                    'INSERT INTO "project_members" ("id", "userId", "projectId", "joinedAt") VALUES (?, ?, ?, ?)',
                    (generate_uuid(), user_id, project_id, now),
                )

        return await ProjectService.get_project(project_id)

    @staticmethod
    async def get_project(project_id: str) -> Dict[str, Any]:
        project = await db.project.find_unique(where={"id": project_id})
        if not project:
            raise NotFoundException(f"Project {project_id} not found")

        pm_user_id = _row_get(project, "pmUserId", "pmuserid")
        pm_user = await db.user.find_unique(where={"id": pm_user_id}) if pm_user_id else None
        member_ids = await ProjectService._get_member_ids(project_id)

        return {
            "id": project["id"],
            "name": project["name"],
            "description": project.get("description"),
            "pmUserId": pm_user_id,
            "pmUser": {
                "id": pm_user["id"],
                "fullName": _row_get(pm_user, "fullName", "fullname"),
                "email": pm_user["email"],
            }
            if pm_user
            else None,
            "members": member_ids,
            "memberCount": len(member_ids),
            "isArchived": bool(_row_get(project, "isArchived", "isarchived")),
            "createdAt": _row_get(project, "createdAt", "createdat"),
            "updatedAt": _row_get(project, "updatedAt", "updatedat"),
        }

    @staticmethod
    async def update_project(
        project_id: str,
        name: Optional[str] = None,
        description: Optional[str] = None,
        pm_user_id: Optional[str] = None,
        member_ids: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        project = await db.project.find_unique(where={"id": project_id})
        if not project:
            raise NotFoundException(f"Project {project_id} not found")

        update_data: Dict[str, Any] = {"updatedAt": datetime.utcnow().isoformat()}
        if name is not None:
            update_data["name"] = name
        if description is not None:
            update_data["description"] = description
        if pm_user_id is not None:
            pm_user = await db.user.find_unique(where={"id": pm_user_id})
            if not pm_user:
                raise NotFoundException(f"PM user {pm_user_id} not found")
            update_data["pmUserId"] = pm_user_id

        await db.project.update(where={"id": project_id}, data=update_data)

        if member_ids is not None:
            db._db.execute('DELETE FROM "project_members" WHERE "projectId" = ?', (project_id,))
            now = datetime.utcnow().isoformat()
            for user_id in member_ids:
                user = await db.user.find_unique(where={"id": user_id})
                if not user:
                    continue
                db._db.execute(
                    'INSERT INTO "project_members" ("id", "userId", "projectId", "joinedAt") VALUES (?, ?, ?, ?)',
                    (generate_uuid(), user_id, project_id, now),
                )

        return await ProjectService.get_project(project_id)

    @staticmethod
    async def delete_project(project_id: str) -> bool:
        project = await db.project.find_unique(where={"id": project_id})
        if not project:
            raise NotFoundException(f"Project {project_id} not found")

        db._db.execute('DELETE FROM "project_members" WHERE "projectId" = ?', (project_id,))
        await db.project.delete(where={"id": project_id})
        return True

    @staticmethod
    async def archive_project(project_id: str) -> Dict[str, Any]:
        project = await db.project.find_unique(where={"id": project_id})
        if not project:
            raise NotFoundException(f"Project {project_id} not found")

        await db.project.update(
            where={"id": project_id},
            data={"isArchived": True, "updatedAt": datetime.utcnow().isoformat()},
        )
        return await ProjectService.get_project(project_id)

    @staticmethod
    async def add_members(project_id: str, user_ids: List[str]) -> Dict[str, int]:
        project = await db.project.find_unique(where={"id": project_id})
        if not project:
            raise NotFoundException(f"Project {project_id} not found")

        added_count = 0
        now = datetime.utcnow().isoformat()
        for user_id in user_ids:
            user = await db.user.find_unique(where={"id": user_id})
            if not user:
                continue
            existing = db._db.execute_one(
                'SELECT "id" FROM "project_members" WHERE "projectId" = ? AND "userId" = ?',
                (project_id, user_id),
            )
            if existing:
                continue
            db._db.execute(
                'INSERT INTO "project_members" ("id", "userId", "projectId", "joinedAt") VALUES (?, ?, ?, ?)',
                (generate_uuid(), user_id, project_id, now),
            )
            added_count += 1

        return {"addedCount": added_count}

    @staticmethod
    async def remove_member(project_id: str, user_id: str) -> bool:
        project = await db.project.find_unique(where={"id": project_id})
        if not project:
            raise NotFoundException(f"Project {project_id} not found")

        membership = db._db.execute_one(
            'SELECT "id" FROM "project_members" WHERE "projectId" = ? AND "userId" = ?',
            (project_id, user_id),
        )
        if not membership:
            raise NotFoundException(f"User {user_id} is not a member of project {project_id}")

        db._db.execute('DELETE FROM "project_members" WHERE "id" = ?', (membership["id"],))
        return True
