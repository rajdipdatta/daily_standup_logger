from typing import Optional


class AppException(Exception):
    """Base application exception."""
    def __init__(self, message: str, status_code: int = 500, error_code: str = "INTERNAL_ERROR"):
        self.message = message
        self.status_code = status_code
        self.error_code = error_code
        super().__init__(self.message)


class AuthException(AppException):
    """Authentication exception."""
    def __init__(self, message: str = "Authentication failed"):
        super().__init__(message, 401, "AUTH_ERROR")


class UnauthorizedException(AppException):
    """Unauthorized access exception."""
    def __init__(self, message: str = "Unauthorized"):
        super().__init__(message, 401, "UNAUTHORIZED")


class ForbiddenException(AppException):
    """Forbidden access exception."""
    def __init__(self, message: str = "Forbidden"):
        super().__init__(message, 403, "FORBIDDEN")


class NotFoundException(AppException):
    """Resource not found exception."""
    def __init__(self, message: str = "Resource not found"):
        super().__init__(message, 404, "NOT_FOUND")


class ConflictException(AppException):
    """Conflict exception (e.g., duplicate resource)."""
    def __init__(self, message: str = "Resource already exists"):
        super().__init__(message, 409, "CONFLICT")


class ValidationException(AppException):
    """Validation error exception."""
    def __init__(self, message: str = "Validation failed", fields: Optional[list] = None):
        super().__init__(message, 422, "VALIDATION_ERROR")
        self.fields = fields or []


class EditWindowExpiredException(AppException):
    """Edit window expired exception."""
    def __init__(self, message: str = "Edit window has expired"):
        super().__init__(message, 403, "EDIT_WINDOW_EXPIRED")
