from app.utils.exceptions import AppException, ValidationException
from typing import Optional


class ValidationErrorCollector:
    """Collect validation errors."""
    
    def __init__(self):
        self.errors = []
    
    def add_error(self, field: str, message: str):
        """Add a validation error."""
        self.errors.append({"field": field, "message": message})
    
    def has_errors(self) -> bool:
        """Check if there are any validation errors."""
        return len(self.errors) > 0
    
    def raise_if_errors(self, message: str = "Validation failed"):
        """Raise ValidationException if there are errors."""
        if self.has_errors():
            raise ValidationException(message, self.errors)


def validate_time_format(time_str: str) -> bool:
    """Validate HH:mm time format."""
    try:
        from datetime import datetime
        datetime.strptime(time_str, "%H:%M")
        return True
    except ValueError:
        return False


def validate_date_format(date_str: str) -> bool:
    """Validate YYYY-MM-DD date format."""
    try:
        from datetime import datetime
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False
