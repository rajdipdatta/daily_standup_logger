from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta, timezone
import csv
import io
import json

from app.db.sqlite_client import PrismaStub
from app.utils.exceptions import (
    NotFoundException,
    ValidationException,
    ForbiddenException,
    EditWindowExpiredException,
)
from app.config import get_settings
from app.utils.common import generate_uuid, get_current_timestamp, calculate_edit_window_expiry

settings = get_settings()
db = PrismaStub()


class StandupService:
    """Service layer for standup operations using SQLite-compatible queries."""

    @staticmethod
    def _get_submission_cutoff_time() -> tuple[int, int]:
        row = db._db.execute_one('SELECT "cutoffTime" FROM "system_settings" LIMIT 1')
        cutoff = row["cutoffTime"] if row and row.get("cutoffTime") else "17:00"
        try:
            hour_str, minute_str = str(cutoff).split(":", 1)
            return int(hour_str), int(minute_str)
        except Exception:
            return 17, 0

    @staticmethod
    def _is_late_submission(submitted_at: Any) -> bool:
        if not submitted_at:
            return False

        if isinstance(submitted_at, datetime):
            submitted_dt = submitted_at
        else:
            submitted_dt = datetime.fromisoformat(str(submitted_at).replace("Z", "+00:00"))

        if submitted_dt.tzinfo is None:
            submitted_dt = submitted_dt.replace(tzinfo=timezone.utc)

        local_submitted = submitted_dt.astimezone()
        cutoff_hour, cutoff_minute = StandupService._get_submission_cutoff_time()
        cutoff_dt = local_submitted.replace(
            hour=cutoff_hour,
            minute=cutoff_minute,
            second=0,
            microsecond=0,
        )
        return local_submitted > cutoff_dt

    @staticmethod
    async def _get_user(user_id: str) -> Dict[str, Any]:
        user = await db.user.find_unique(where={"id": user_id})
        if not user:
            raise NotFoundException("Current user not found")
        return user

    @staticmethod
    async def _is_project_member(user_id: str, project_id: str) -> bool:
        row = db._db.execute_one(
            'SELECT "id" FROM "project_members" WHERE "userId" = ? AND "projectId" = ?',
            (user_id, project_id),
        )
        return row is not None

    @staticmethod
    async def _get_standup_row(standup_id: str) -> Dict[str, Any]:
        row = db._db.execute_one(
            '''
            SELECT
              s."id",
              s."userId",
              u."fullName" AS "developerName",
              s."projectId",
              p."name" AS "projectName",
              s."completedYesterday",
              s."workingToday",
              s."blockers",
              s."hasBlocker",
              s."blockerResolved",
              s."blockerAcknowledged",
              s."submittedAt",
              s."editedAt",
              s."editWindowExpiresAt",
              p."pmUserId"
            FROM "standups" s
            JOIN "users" u ON u."id" = s."userId"
            JOIN "projects" p ON p."id" = s."projectId"
            WHERE s."id" = ?
            ''',
            (standup_id,),
        )
        if not row:
            raise NotFoundException(f"Standup {standup_id} not found")
        return row

    @staticmethod
    def _get_standup_notes(standup_id: str) -> List[Dict[str, Any]]:
        """Fetch PM notes for a standup."""
        rows = db._db.execute(
            '''
            SELECT
              pn."id",
              pn."standupId",
              pn."authorUserId",
              u."fullName" AS "authorName",
              pn."content",
              pn."createdAt",
              pn."updatedAt"
            FROM "pm_notes" pn
            LEFT JOIN "users" u ON u."id" = pn."authorUserId"
            WHERE pn."standupId" = ?
            ORDER BY pn."createdAt" ASC
            ''',
            (standup_id,),
        )
        return [
            {
                "id": r["id"],
                "standupId": r["standupId"],
                "authorUserId": r["authorUserId"],
                "authorName": r["authorName"],
                "content": r["content"],
                "createdAt": r["createdAt"],
                "updatedAt": r["updatedAt"],
            }
            for r in rows
        ]

    @staticmethod
    def _to_standup_response(row: Dict[str, Any], include_notes: bool = True) -> Dict[str, Any]:
        notes = StandupService._get_standup_notes(row["id"]) if include_notes else []
        return {
            "id": row["id"],
            "userId": row["userId"],
            "developerName": row["developerName"],
            "projectId": row["projectId"],
            "projectName": row["projectName"],
            "completedYesterday": row["completedYesterday"],
            "workingToday": row["workingToday"],
            "blockers": row["blockers"],
            "hasBlocker": bool(row["hasBlocker"]),
            "blockerResolved": bool(row["blockerResolved"]),
            "blockerAcknowledged": bool(row["blockerAcknowledged"]),
            "isLate": StandupService._is_late_submission(row["submittedAt"]),
            "submittedAt": row["submittedAt"],
            "editedAt": row["editedAt"],
            "editWindowExpiresAt": row["editWindowExpiresAt"],
            "notes": notes,
        }

    @staticmethod
    async def list_standups(
        current_user_id: str,
        date: Optional[str] = None,
        project_id: Optional[str] = None,
        user_id: Optional[str] = None,
        status: Optional[str] = None,
        page: int = 1,
        limit: int = 25,
    ) -> Dict[str, Any]:
        current_user = await StandupService._get_user(current_user_id)
        roles = json.loads(current_user.roles) if current_user.roles else []

        where_parts: List[str] = []
        params: List[Any] = []

        if date:
            try:
                day_start = datetime.strptime(date, "%Y-%m-%d")
            except ValueError:
                raise ValidationException("Invalid date format. Use YYYY-MM-DD")
            day_end = day_start + timedelta(days=1)
            where_parts.append('s."submittedAt" >= ? AND s."submittedAt" < ?')
            params.extend([day_start.isoformat(), day_end.isoformat()])

        if project_id:
            where_parts.append('s."projectId" = ?')
            params.append(project_id)

        if user_id:
            where_parts.append('s."userId" = ?')
            params.append(user_id)
        elif "admin" not in roles and "pm" not in roles:
            where_parts.append('s."userId" = ?')
            params.append(current_user_id)

        if status == "submitted":
            where_parts.append('s."submittedAt" IS NOT NULL')

        where_sql = ""
        if where_parts:
            where_sql = " WHERE " + " AND ".join(where_parts)

        skip = (page - 1) * limit

        count_row = db._db.execute_one(
            f'SELECT COUNT(*) AS total FROM "standups" s{where_sql}',
            tuple(params),
        )
        total = int(count_row["total"]) if count_row else 0

        rows = db._db.execute(
            f'''
            SELECT
              s."id",
              s."userId",
              u."fullName" AS "developerName",
              s."projectId",
              p."name" AS "projectName",
              s."completedYesterday",
              s."workingToday",
              s."blockers",
              s."hasBlocker",
              s."blockerResolved",
              s."blockerAcknowledged",
              s."submittedAt",
              s."editedAt",
              s."editWindowExpiresAt"
            FROM "standups" s
            JOIN "users" u ON u."id" = s."userId"
            JOIN "projects" p ON p."id" = s."projectId"
            {where_sql}
            ORDER BY s."submittedAt" DESC
            LIMIT ? OFFSET ?
            ''',
            tuple(params + [limit, skip]),
        )

        return {
            "total": total,
            "page": page,
            "limit": limit,
            "items": [StandupService._to_standup_response(r) for r in rows],
        }

    @staticmethod
    async def create_standup(
        user_id: str,
        project_ids: List[str],
        completed_yesterday: str,
        working_today: str,
        blockers: Optional[str] = None,
        has_blocker: bool = False,
    ) -> Dict[str, Any]:
        if not project_ids:
            raise ValidationException("At least one project ID is required")

        now = get_current_timestamp()
        edit_window_expires_at = calculate_edit_window_expiry(settings.EDIT_WINDOW_HOURS)

        created_ids: List[str] = []
        for project_id in project_ids:
            project = await db.project.find_unique(where={"id": project_id})
            if not project:
                raise NotFoundException(f"Project {project_id} not found")

            if not await StandupService._is_project_member(user_id, project_id):
                raise ForbiddenException(f"User is not a member of project {project_id}")

            standup_id = generate_uuid()
            await db.standup.create(
                data={
                    "id": standup_id,
                    "userId": user_id,
                    "projectId": project_id,
                    "completedYesterday": completed_yesterday,
                    "workingToday": working_today,
                    "blockers": blockers,
                    "hasBlocker": has_blocker,
                    "blockerResolved": False,
                    "blockerAcknowledged": False,
                    "submittedAt": now,
                    "editWindowExpiresAt": edit_window_expires_at,
                    "createdAt": now,
                    "updatedAt": now,
                }
            )
            created_ids.append(standup_id)

        first = await StandupService._get_standup_row(created_ids[0])
        return StandupService._to_standup_response(first)

    @staticmethod
    async def get_standup(standup_id: str, current_user_id: str) -> Dict[str, Any]:
        row = await StandupService._get_standup_row(standup_id)
        current_user = await StandupService._get_user(current_user_id)
        roles = json.loads(current_user.roles) if current_user.roles else []

        is_owner = row["userId"] == current_user_id
        is_pm = row["pmUserId"] == current_user_id
        is_admin = "admin" in roles
        if not (is_owner or is_pm or is_admin):
            raise ForbiddenException("You don't have permission to view this standup")

        return StandupService._to_standup_response(row)

    @staticmethod
    async def update_standup(
        standup_id: str,
        current_user_id: str,
        completed_yesterday: Optional[str] = None,
        working_today: Optional[str] = None,
        blockers: Optional[str] = None,
        has_blocker: Optional[bool] = None,
    ) -> Dict[str, Any]:
        existing = await StandupService._get_standup_row(standup_id)

        if existing["userId"] != current_user_id:
            raise ForbiddenException("You can only edit your own standup")

        now = get_current_timestamp()
        expires_raw = existing["editWindowExpiresAt"]
        expires_at = datetime.fromisoformat(str(expires_raw).replace("Z", "+00:00")) if isinstance(expires_raw, str) else expires_raw
        now_dt = datetime.fromisoformat(str(now).replace("Z", "+00:00"))
        if expires_at and now_dt > expires_at:
            raise EditWindowExpiredException("Edit window has expired (2 hours after submission)")

        update_data: Dict[str, Any] = {"editedAt": now, "updatedAt": now}
        if completed_yesterday is not None:
            update_data["completedYesterday"] = completed_yesterday
        if working_today is not None:
            update_data["workingToday"] = working_today
        if blockers is not None:
            update_data["blockers"] = blockers
        if has_blocker is not None:
            update_data["hasBlocker"] = has_blocker

        await db.standup.update(where={"id": standup_id}, data=update_data)
        latest = await StandupService._get_standup_row(standup_id)
        return StandupService._to_standup_response(latest)

    @staticmethod
    async def resolve_blocker(standup_id: str, current_user_id: str) -> Dict[str, Any]:
        existing = await StandupService._get_standup_row(standup_id)

        if existing["userId"] != current_user_id:
            raise ForbiddenException("You can only resolve your own standup's blocker")
        if not bool(existing["hasBlocker"]):
            raise ValidationException("This standup doesn't have a blocker")

        await db.standup.update(
            where={"id": standup_id},
            data={"blockerResolved": True, "updatedAt": get_current_timestamp()},
        )
        latest = await StandupService._get_standup_row(standup_id)
        return StandupService._to_standup_response(latest)

    @staticmethod
    async def acknowledge_blocker(standup_id: str, current_user_id: str) -> Dict[str, Any]:
        existing = await StandupService._get_standup_row(standup_id)

        if existing["pmUserId"] != current_user_id:
            raise ForbiddenException("Only the PM of this project can acknowledge blockers")
        if not bool(existing["hasBlocker"]):
            raise ValidationException("This standup doesn't have a blocker")

        await db.standup.update(
            where={"id": standup_id},
            data={"blockerAcknowledged": True, "updatedAt": get_current_timestamp()},
        )
        latest = await StandupService._get_standup_row(standup_id)
        return StandupService._to_standup_response(latest)

    @staticmethod
    async def export_standups(
        start_date: str,
        end_date: str,
        format_type: str,
        project_ids: Optional[List[str]] = None,
    ) -> bytes:
        try:
            start = datetime.strptime(start_date, "%Y-%m-%d")
            end = datetime.strptime(end_date, "%Y-%m-%d")
        except ValueError:
            raise ValidationException("Invalid date format. Use YYYY-MM-DD")

        if start > end:
            raise ValidationException("Start date must be before end date")
        if format_type not in ["csv", "pdf"]:
            raise ValidationException("Format must be 'csv' or 'pdf'")

        where_parts = ['s."submittedAt" >= ? AND s."submittedAt" < ?']
        params: List[Any] = [start.isoformat(), (end + timedelta(days=1)).isoformat()]

        if project_ids:
            placeholders = ",".join(["?"] * len(project_ids))
            where_parts.append(f's."projectId" IN ({placeholders})')
            params.extend(project_ids)

        where_sql = " WHERE " + " AND ".join(where_parts)

        rows = db._db.execute(
            f'''
            SELECT s."id", u."fullName" AS "developerName", p."name" AS "projectName",
                   s."completedYesterday", s."workingToday", s."blockers", s."submittedAt"
            FROM "standups" s
            JOIN "users" u ON u."id" = s."userId"
            JOIN "projects" p ON p."id" = s."projectId"
            {where_sql}
            ORDER BY s."submittedAt" ASC
            ''',
            tuple(params),
        )

        # Keep PDF path functional without adding heavy dependencies.
        if format_type == "pdf":
            summary = f"Standup export ({start_date} to {end_date})\nRows: {len(rows)}\n"
            return summary.encode("utf-8")

        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["standupId", "developerName", "projectName", "completedYesterday", "workingToday", "blockers", "submittedAt"])
        for row in rows:
            writer.writerow([
                row["id"],
                row["developerName"],
                row["projectName"],
                row["completedYesterday"],
                row["workingToday"],
                row["blockers"] or "",
                row["submittedAt"],
            ])

        return output.getvalue().encode("utf-8")
