from fastapi import APIRouter

from app.ai.router import router as ai_router
from app.agents.router import router as agent_router
from app.auth.router import router as auth_router
from app.conversations.router import (
    router as conversation_router,
)
from app.documents.router import (
    router as document_router,
)
from app.messages.router import router as message_router
from app.organizations.router import (
    router as organization_router,
)
from app.projects.router import router as project_router

api_router = APIRouter()

api_router.include_router(auth_router)

api_router.include_router(
    organization_router,
)

api_router.include_router(
    project_router,
)

api_router.include_router(
    agent_router,
)

api_router.include_router(
    conversation_router,
)

api_router.include_router(
    message_router,
)

api_router.include_router(
    document_router,
)

api_router.include_router(
    ai_router,
)