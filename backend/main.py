from fastapi import FastAPI

from app.api.router import api_router
from app.core.config import settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import configure_logging

# Configure logging first
configure_logging()

# Create FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
)

# Register global exception handlers
register_exception_handlers(app)

# Register all API routes
app.include_router(api_router)