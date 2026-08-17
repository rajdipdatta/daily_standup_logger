from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
import json
from app.db.sqlite_client import PrismaStub
from app.utils.exceptions import ValidationException
from app.utils.common import get_current_timestamp, generate_uuid

db = PrismaStub()


class ReportService:
    """Service layer for report operations."""
    
    @staticmethod
    async def get_compliance_report(
        start_date: str,
        end_date: str,
        project_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get compliance rate report.
        
        Args:
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            project_id: Optional project filter
            
        Returns:
            Compliance report with daily breakdown
            
        Raises:
            ValidationException: If dates invalid
        """
        # Validate date format and range
        try:
            start = datetime.strptime(start_date, "%Y-%m-%d")
            end = datetime.strptime(end_date, "%Y-%m-%d")
        except ValueError:
            raise ValidationException("Invalid date format. Use YYYY-MM-DD")
        
        if start > end:
            raise ValidationException("Start date must be before end date")
        
        project_filter = ""
        params: List[Any] = [start.isoformat(), (end + timedelta(days=1)).isoformat()]
        if project_id:
            project_filter = ' AND s."projectId" = ?'
            params.append(project_id)

        rows = db._db.execute(
            f'''
            SELECT DATE(s."submittedAt") AS "day", COUNT(*) AS "submittedCount"
            FROM "standups" s
            WHERE s."submittedAt" >= ? AND s."submittedAt" < ?{project_filter}
            GROUP BY DATE(s."submittedAt")
            ORDER BY DATE(s."submittedAt") ASC
            ''',
            tuple(params),
        )

        if project_id:
            expected_row = db._db.execute_one(
                '''
                SELECT COUNT(*) AS expectedCount
                FROM "project_members"
                WHERE "projectId" = ?
                ''',
                (project_id,),
            )
        else:
            expected_row = db._db.execute_one(
                '''
                SELECT COUNT(*) AS expectedCount
                FROM "project_members" pm
                JOIN "projects" p ON p."id" = pm."projectId"
                WHERE p."isArchived" = 0
                ''',
            )

        expected_per_day = int(expected_row["expectedCount"]) if expected_row else 0
        by_day = {r["day"]: int(r["submittedCount"]) for r in rows}

        daily_data = []
        cursor = start
        total_submitted = 0
        total_expected = 0
        while cursor <= end:
            key = cursor.strftime("%Y-%m-%d")
            submitted = by_day.get(key, 0)
            daily_data.append({
                "date": key,
                "submittedCount": submitted,
                "expectedCount": expected_per_day,
            })
            total_submitted += submitted
            total_expected += expected_per_day
            cursor += timedelta(days=1)

        compliance_rate = (total_submitted / total_expected * 100) if total_expected > 0 else 0.0
        return {
            "complianceRate": round(compliance_rate, 2),
            "dailyData": daily_data,
        }
    
    @staticmethod
    async def get_blocker_frequency_report(
        start_date: str,
        end_date: str,
        project_id: Optional[str] = None,
        user_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get blocker frequency report (count per developer).
        
        Args:
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            project_id: Optional project filter
            user_id: Optional user filter
            
        Returns:
            Blocker frequency data
            
        Raises:
            ValidationException: If dates invalid
        """
        # Validate dates
        try:
            start = datetime.strptime(start_date, "%Y-%m-%d")
            end = datetime.strptime(end_date, "%Y-%m-%d")
        except ValueError:
            raise ValidationException("Invalid date format. Use YYYY-MM-DD")
        
        if start > end:
            raise ValidationException("Start date must be before end date")
        
        where_parts = ['s."submittedAt" >= ?', 's."submittedAt" < ?', 's."hasBlocker" = 1']
        params: List[Any] = [start.isoformat(), (end + timedelta(days=1)).isoformat()]

        if project_id:
            where_parts.append('s."projectId" = ?')
            params.append(project_id)
        if user_id:
            where_parts.append('s."userId" = ?')
            params.append(user_id)

        where_sql = " WHERE " + " AND ".join(where_parts)
        rows = db._db.execute(
            f'''
            SELECT u."fullName" AS "developerName", COUNT(*) AS "blockerCount"
            FROM "standups" s
            JOIN "users" u ON u."id" = s."userId"
            {where_sql}
            GROUP BY u."fullName"
            ORDER BY COUNT(*) DESC
            ''',
            tuple(params),
        )

        return {
            "items": [
                {
                    "developerName": r["developerName"],
                    "blockerCount": int(r["blockerCount"]),
                }
                for r in rows
            ]
        }
    
    @staticmethod
    async def get_weekly_summary_report(
        start_date: str,
        end_date: str,
        project_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get weekly summary report per project.
        
        Args:
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            project_id: Optional project filter
            
        Returns:
            Weekly summary data
            
        Raises:
            ValidationException: If dates invalid
        """
        # Validate dates
        try:
            start = datetime.strptime(start_date, "%Y-%m-%d")
            end = datetime.strptime(end_date, "%Y-%m-%d")
        except ValueError:
            raise ValidationException("Invalid date format. Use YYYY-MM-DD")
        
        if start > end:
            raise ValidationException("Start date must be before end date")
        
        project_filter = ""
        params: List[Any] = [start.isoformat(), (end + timedelta(days=1)).isoformat()]
        if project_id:
            project_filter = ' AND s."projectId" = ?'
            params.append(project_id)

        rows = db._db.execute(
            f'''
            SELECT
              p."id" AS "projectId",
              p."name" AS "projectName",
              DATE(s."submittedAt", '-' || ((CAST(strftime('%w', s."submittedAt") AS INTEGER) + 6) % 7) || ' days') AS "weekStartDate",
              COUNT(*) AS "submittedCount",
              SUM(CASE WHEN s."hasBlocker" = 1 THEN 1 ELSE 0 END) AS "blockerCount"
            FROM "standups" s
            JOIN "projects" p ON p."id" = s."projectId"
            WHERE s."submittedAt" >= ? AND s."submittedAt" < ?{project_filter}
            GROUP BY p."id", p."name", "weekStartDate"
            ORDER BY "weekStartDate" ASC, p."name" ASC
            ''',
            tuple(params),
        )

        items = []
        for r in rows:
            members_row = db._db.execute_one(
                'SELECT COUNT(*) AS memberCount FROM "project_members" WHERE "projectId" = ?',
                (r["projectId"],),
            )
            member_count = int(members_row["memberCount"]) if members_row else 0
            expected_count = member_count * 7
            submitted_count = int(r["submittedCount"])

            items.append(
                {
                    "weekStartDate": r["weekStartDate"],
                    "projectName": r["projectName"],
                    "submittedCount": submitted_count,
                    "missingCount": max(0, expected_count - submitted_count),
                    "blockerCount": int(r["blockerCount"] or 0),
                }
            )

        return {"items": items}


class SettingsService:
    """Service layer for system settings."""
    
    @staticmethod
    def _map_settings_row(settings: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "id": settings["id"],
            "reminderTime": settings["reminderTime"],
            "remindersEnabled": bool(settings["remindersEnabled"]),
            "cutoffTime": settings["cutoffTime"],
            "workingDays": json.loads(settings["workingDays"]) if settings["workingDays"] else [],
            "holidays": json.loads(settings["holidays"]) if settings["holidays"] else [],
            "emailNotificationsEnabled": bool(settings["emailNotificationsEnabled"]),
            "updatedAt": settings["updatedAt"],
        }

    @staticmethod
    async def get_settings() -> Dict[str, Any]:
        """
        Get system settings.
        
        Returns:
            System settings object
        """
        settings = db._db.execute_one('SELECT * FROM "system_settings" LIMIT 1')

        if not settings:
            settings_id = "settings-1"
            now = get_current_timestamp()
            db._db.execute(
                '''
                INSERT INTO "system_settings"
                ("id", "reminderTime", "remindersEnabled", "cutoffTime", "workingDays", "holidays", "emailNotificationsEnabled", "updatedAt")
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''',
                (
                    settings_id,
                    "09:00",
                    True,
                    "17:00",
                    json.dumps(["mon", "tue", "wed", "thu", "fri"]),
                    json.dumps([]),
                    True,
                    now,
                ),
            )
            settings = db._db.execute_one('SELECT * FROM "system_settings" WHERE "id" = ?', (settings_id,))

        return SettingsService._map_settings_row(settings)

    @staticmethod
    async def update_settings(
        reminder_time: Optional[str] = None,
        reminders_enabled: Optional[bool] = None,
        cutoff_time: Optional[str] = None,
        working_days: Optional[List[str]] = None,
        holidays: Optional[List[str]] = None,
        email_notifications_enabled: Optional[bool] = None
    ) -> Dict[str, Any]:
        """
        Update system settings.
        """
        settings = db._db.execute_one('SELECT * FROM "system_settings" LIMIT 1')
        if not settings:
            await SettingsService.get_settings()
            settings = db._db.execute_one('SELECT * FROM "system_settings" LIMIT 1')

        update_data: Dict[str, Any] = {}

        if reminder_time is not None:
            try:
                datetime.strptime(reminder_time, "%H:%M")
                update_data["reminderTime"] = reminder_time
            except ValueError:
                raise ValidationException("Invalid time format. Use HH:mm")

        if reminders_enabled is not None:
            update_data["remindersEnabled"] = reminders_enabled

        if cutoff_time is not None:
            try:
                datetime.strptime(cutoff_time, "%H:%M")
                update_data["cutoffTime"] = cutoff_time
            except ValueError:
                raise ValidationException("Invalid time format. Use HH:mm")

        if working_days is not None:
            update_data["workingDays"] = json.dumps(working_days)

        if holidays is not None:
            for holiday in holidays:
                try:
                    datetime.strptime(holiday, "%Y-%m-%d")
                except ValueError:
                    raise ValidationException(f"Invalid date format for holiday: {holiday}. Use YYYY-MM-DD")
            update_data["holidays"] = json.dumps(holidays)

        if email_notifications_enabled is not None:
            update_data["emailNotificationsEnabled"] = email_notifications_enabled

        if update_data:
            update_data["updatedAt"] = get_current_timestamp()
            set_clause = ", ".join([f'"{k}" = ?' for k in update_data.keys()])
            values = list(update_data.values())
            values.append(settings["id"])
            db._db.execute(
                f'UPDATE "system_settings" SET {set_clause} WHERE "id" = ?',
                tuple(values),
            )

        latest = db._db.execute_one('SELECT * FROM "system_settings" WHERE "id" = ?', (settings["id"],))
        return SettingsService._map_settings_row(latest)


class AuditService:
    """Service layer for audit logging."""
    
    @staticmethod
    async def list_audit_logs(
        actor_user_id: Optional[str] = None,
        action: Optional[str] = None,
        entity_type: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        page: int = 1,
        limit: int = 25
    ) -> Dict[str, Any]:
        """
        List audit logs (admin only).
        
        Args:
            actor_user_id: Filter by actor
            action: Filter by action
            entity_type: Filter by entity type
            start_date: Filter by date range start
            end_date: Filter by date range end
            page: Page number
            limit: Items per page
            
        Returns:
            Paginated audit logs
        """
        where_parts: List[str] = []
        params: List[Any] = []

        if actor_user_id:
            where_parts.append('a."actorUserId" = ?')
            params.append(actor_user_id)
        if action:
            where_parts.append('a."action" = ?')
            params.append(action)
        if entity_type:
            where_parts.append('a."entityType" = ?')
            params.append(entity_type)
        if start_date and end_date:
            try:
                start = datetime.strptime(start_date, "%Y-%m-%d")
                end = datetime.strptime(end_date, "%Y-%m-%d") + timedelta(days=1)
                where_parts.append('a."occurredAt" >= ? AND a."occurredAt" < ?')
                params.extend([start.isoformat(), end.isoformat()])
            except ValueError:
                raise ValidationException("Invalid date format. Use YYYY-MM-DD")

        where_sql = ""
        if where_parts:
            where_sql = " WHERE " + " AND ".join(where_parts)

        skip = (page - 1) * limit

        count_row = db._db.execute_one(
            f'SELECT COUNT(*) AS total FROM "audit_logs" a{where_sql}',
            tuple(params),
        )
        total = int(count_row["total"]) if count_row else 0

        rows = db._db.execute(
            f'''
            SELECT
              a."id",
              a."actorUserId",
              u."fullName" AS "actorName",
              a."action",
              a."entityType",
              a."entityId",
              a."metadata",
              a."occurredAt"
            FROM "audit_logs" a
            LEFT JOIN "users" u ON u."id" = a."actorUserId"
            {where_sql}
            ORDER BY a."occurredAt" DESC
            LIMIT ? OFFSET ?
            ''',
            tuple(params + [limit, skip]),
        )

        return {
            "total": total,
            "page": page,
            "limit": limit,
            "items": [
                {
                    "id": row["id"],
                    "actorUserId": row["actorUserId"],
                    "actorName": row["actorName"] or "Unknown",
                    "action": row["action"],
                    "entityType": row["entityType"],
                    "entityId": row["entityId"],
                    "metadataSummary": row["metadata"],
                    "occurredAt": row["occurredAt"],
                }
                for row in rows
            ],
        }
    
    @staticmethod
    async def log_action(
        actor_user_id: str,
        action: str,
        entity_type: str,
        entity_id: Optional[str] = None,
        project_id: Optional[str] = None,
        standup_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Create an audit log entry.
        
        Args:
            actor_user_id: User who performed action
            action: Action type (CREATE, UPDATE, DELETE, etc.)
            entity_type: Type of entity (USER, PROJECT, STANDUP, etc.)
            entity_id: ID of entity
            project_id: Related project ID if applicable
            standup_id: Related standup ID if applicable
            metadata: Additional metadata as JSON
            
        Returns:
            Created audit log entry
        """
        log_id = generate_uuid()
        db._db.execute(
            '''
            INSERT INTO "audit_logs" ("id", "actorUserId", "action", "entityType", "entityId", "projectId", "standupId", "metadata", "occurredAt")
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''',
            (
                log_id,
                actor_user_id,
                action,
                entity_type,
                entity_id,
                project_id,
                standup_id,
                json.dumps(metadata) if metadata else None,
                get_current_timestamp(),
            ),
        )

        return {
            "id": log_id,
            "actorUserId": actor_user_id,
            "actorName": "",
            "action": action,
            "entityType": entity_type,
            "entityId": entity_id,
            "metadataSummary": json.dumps(metadata) if metadata else None,
            "occurredAt": get_current_timestamp(),
        }
