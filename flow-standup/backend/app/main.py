from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
import logging
import sys

from app.config import get_settings
from app.utils.exceptions import AppException, ValidationException

settings = get_settings()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Team Daily Standup Logger API",
    description="REST API for Team Daily Standup Logger",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_origin_regex=settings.CORS_ALLOW_ORIGIN_REGEX,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "HEAD", "PATCH"],
    allow_headers=["Content-Type", "Authorization", "Accept", "Origin"],
    expose_headers=["Content-Type", "Authorization"],
    max_age=3600,
)


# Exception handlers
@app.exception_handler(AppException)
async def app_exception_handler(request, exc: AppException):
    """Handle custom app exceptions."""
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.error_code, "message": exc.message}
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc: RequestValidationError):
    """Handle Pydantic validation errors."""
    fields = []
    for error in exc.errors():
        fields.append({
            "field": ".".join(str(x) for x in error["loc"][1:]),
            "message": error["msg"]
        })
    
    return JSONResponse(
        status_code=422,
        content={
            "error": "VALIDATION_ERROR",
            "message": "Validation failed",
            "fields": fields
        }
    )


# Health check endpoint
@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "version": "1.0.0",
        "env": settings.ENV
    }


# Try to include routers, but handle import errors gracefully
try:
    from app.api import (
        auth_routes,
        user_routes,
        project_routes,
        standup_routes,
        pm_note_routes,
        notification_routes,
        report_routes,
        settings_routes,
        audit_routes
    )
    
    # Include routers
    app.include_router(auth_routes.router, prefix=settings.API_V1_STR)
    app.include_router(user_routes.router, prefix=settings.API_V1_STR)
    app.include_router(project_routes.router, prefix=settings.API_V1_STR)
    app.include_router(standup_routes.router, prefix=settings.API_V1_STR)
    app.include_router(pm_note_routes.router, prefix=settings.API_V1_STR)
    app.include_router(notification_routes.router, prefix=settings.API_V1_STR)
    app.include_router(report_routes.router, prefix=settings.API_V1_STR)
    app.include_router(settings_routes.router, prefix=settings.API_V1_STR)
    app.include_router(audit_routes.router, prefix=settings.API_V1_STR)
    logger.info("✓ All API routes loaded successfully")
except ImportError as e:
    logger.warning(f"⚠ Could not load API routes: {str(e)}")
    logger.warning("Database operations will not be available until Prisma is properly configured")
    logger.info("Try running: python -m prisma generate")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=3000,
        reload=settings.DEBUG
    )
