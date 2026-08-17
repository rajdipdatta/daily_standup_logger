from typing import Optional, Dict, Any
import json

from app.db.sqlite_client import PrismaStub
from app.utils.exceptions import NotFoundException, ForbiddenException
from app.utils.common import generate_uuid, get_current_timestamp

db = PrismaStub()


class PMNoteService:
    """Service layer for PM note operations."""

    @staticmethod
    async def _standup_with_project(standup_id: str) -> Dict[str, Any]:
        row = db._db.execute_one(
            '''
            SELECT s."id", s."projectId", s."userId", p."pmUserId", p."name" AS "projectName"
            FROM "standups" s
            JOIN "projects" p ON p."id" = s."projectId"
            WHERE s."id" = ?
            ''',
            (standup_id,),
        )
        if not row:
            raise NotFoundException(f"Standup {standup_id} not found")
        return row

    @staticmethod
    async def create_note(
        standup_id: str,
        author_user_id: str,
        content: str,
    ) -> Dict[str, Any]:
        standup = await PMNoteService._standup_with_project(standup_id)

        if standup["pmUserId"] != author_user_id:
            raise ForbiddenException("Only the PM of this project can create notes")

        developer_user_id = standup.get("userId")
        project_name = standup.get("projectName", "a project")

        note_id = generate_uuid()
        now = get_current_timestamp()
        db._db.execute(
            '''
            INSERT INTO "pm_notes" ("id", "standupId", "authorUserId", "content", "createdAt", "updatedAt")
            VALUES (?, ?, ?, ?, ?, ?)
            ''',
            (note_id, standup_id, author_user_id, content, now, now),
        )

        note = db._db.execute_one('SELECT * FROM "pm_notes" WHERE "id" = ?', (note_id,))
        
        # Create a notification for the developer
        if developer_user_id:
            await NotificationService.create_notification(
                developer_user_id,
                "note_added",
                f"PM has added a note to your standup for {project_name}",
                f"/dashboard"
            )

        return {
            "id": note["id"],
            "standupId": note["standupId"],
            "authorUserId": note["authorUserId"],
            "content": note["content"],
            "createdAt": note["createdAt"],
            "updatedAt": note["updatedAt"],
        }

    @staticmethod
    async def update_note(
        standup_id: str,
        note_id: str,
        author_user_id: str,
        content: Optional[str] = None,
    ) -> Dict[str, Any]:
        note = db._db.execute_one('SELECT * FROM "pm_notes" WHERE "id" = ?', (note_id,))
        if not note:
            raise NotFoundException(f"Note {note_id} not found")

        if note["standupId"] != standup_id:
            raise NotFoundException(f"Note {note_id} not found in standup {standup_id}")

        if note["authorUserId"] != author_user_id:
            raise ForbiddenException("You can only edit your own notes")

        update_content = content if content is not None else note["content"]
        db._db.execute(
            'UPDATE "pm_notes" SET "content" = ?, "updatedAt" = ? WHERE "id" = ?',
            (update_content, get_current_timestamp(), note_id),
        )

        updated = db._db.execute_one('SELECT * FROM "pm_notes" WHERE "id" = ?', (note_id,))
        return {
            "id": updated["id"],
            "standupId": updated["standupId"],
            "authorUserId": updated["authorUserId"],
            "content": updated["content"],
            "createdAt": updated["createdAt"],
            "updatedAt": updated["updatedAt"],
        }

    @staticmethod
    async def delete_note(
        standup_id: str,
        note_id: str,
        author_user_id: str,
    ) -> bool:
        note = db._db.execute_one('SELECT * FROM "pm_notes" WHERE "id" = ?', (note_id,))
        if not note:
            raise NotFoundException(f"Note {note_id} not found")

        if note["standupId"] != standup_id:
            raise NotFoundException(f"Note {note_id} not found in standup {standup_id}")

        if note["authorUserId"] != author_user_id:
            raise ForbiddenException("You can only delete your own notes")

        db._db.execute('DELETE FROM "pm_notes" WHERE "id" = ?', (note_id,))
        return True


class NotificationService:
    """Service layer for notification operations."""

    @staticmethod
    async def list_notifications(
        user_id: str,
        is_read: Optional[bool] = None,
        page: int = 1,
        limit: int = 25,
    ) -> Dict[str, Any]:
        where_parts = ['"recipientUserId" = ?']
        params = [user_id]

        if is_read is not None:
            where_parts.append('"isRead" = ?')
            params.append(bool(is_read))

        where_sql = " WHERE " + " AND ".join(where_parts)
        skip = (page - 1) * limit

        count_row = db._db.execute_one(
            f'SELECT COUNT(*) AS total FROM "notifications"{where_sql}',
            tuple(params),
        )
        total = int(count_row["total"]) if count_row else 0

        unread_row = db._db.execute_one(
            'SELECT COUNT(*) AS unreadCount FROM "notifications" WHERE "recipientUserId" = ? AND "isRead" = 0',
            (user_id,),
        )
        unread_count = int(unread_row["unreadCount"]) if unread_row else 0

        rows = db._db.execute(
            f'''
            SELECT * FROM "notifications"
            {where_sql}
            ORDER BY "sentAt" DESC
            LIMIT ? OFFSET ?
            ''',
            tuple(params + [limit, skip]),
        )

        return {
            "total": total,
            "unreadCount": unread_count,
            "items": [
                {
                    "id": row["id"],
                    "recipientUserId": row["recipientUserId"],
                    "type": row["type"],
                    "message": row["message"],
                    "actionLink": row["actionLink"],
                    "isRead": bool(row["isRead"]),
                    "sentAt": row["sentAt"],
                }
                for row in rows
            ],
        }

    @staticmethod
    async def mark_as_read(user_id: str, notification_id: str) -> bool:
        notification = db._db.execute_one('SELECT * FROM "notifications" WHERE "id" = ?', (notification_id,))
        if not notification:
            raise NotFoundException(f"Notification {notification_id} not found")

        if notification["recipientUserId"] != user_id:
            raise ForbiddenException("This notification doesn't belong to you")

        db._db.execute(
            'UPDATE "notifications" SET "isRead" = 1 WHERE "id" = ?',
            (notification_id,),
        )
        return True

    @staticmethod
    async def mark_all_as_read(user_id: str) -> bool:
        db._db.execute(
            'UPDATE "notifications" SET "isRead" = 1 WHERE "recipientUserId" = ? AND "isRead" = 0',
            (user_id,),
        )
        return True

    @staticmethod
    async def create_notification(
        recipient_user_id: str,
        notification_type: str,
        message: str,
        action_link: Optional[str] = None,
    ) -> Dict[str, Any]:
        notif_id = generate_uuid()
        sent_at = get_current_timestamp()
        db._db.execute(
            '''
            INSERT INTO "notifications" ("id", "recipientUserId", "type", "message", "actionLink", "isRead", "sentAt")
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ''',
            (notif_id, recipient_user_id, notification_type, message, action_link, False, sent_at),
        )

        row = db._db.execute_one('SELECT * FROM "notifications" WHERE "id" = ?', (notif_id,))
        return {
            "id": row["id"],
            "recipientUserId": row["recipientUserId"],
            "type": row["type"],
            "message": row["message"],
            "actionLink": row["actionLink"],
            "isRead": bool(row["isRead"]),
            "sentAt": row["sentAt"],
        }
