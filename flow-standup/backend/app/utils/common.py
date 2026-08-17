import uuid
from datetime import datetime, timezone, timedelta


def generate_uuid() -> str:
    """Generate a CUID-like UUID for compatibility with schema."""
    return str(uuid.uuid4())


def get_current_timestamp() -> datetime:
    """Get current UTC timestamp (timezone-aware)."""
    return datetime.now(timezone.utc)


def calculate_edit_window_expiry(hours: int) -> datetime:
    """Calculate edit window expiry time (timezone-aware UTC)."""
    return datetime.now(timezone.utc) + timedelta(hours=hours)
