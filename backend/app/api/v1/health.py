import logging

from fastapi import APIRouter

from app.schemas.response import SuccessResponse

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get(
    "/health",
    response_model=SuccessResponse,
    tags=["Health"],
)
def health_check():
    logger.info("Health check endpoint accessed.")

    return SuccessResponse(
        message="Health check successful.",
        data={
            "status": "healthy",
            "service": "Enterprise-AgentBench",
        },
    )