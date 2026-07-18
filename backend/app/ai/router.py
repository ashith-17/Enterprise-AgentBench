from fastapi import APIRouter
from fastapi import Depends

from sqlalchemy.orm import Session

from app.ai.runtime.conversation_engine import (
    ConversationEngine,
)
from app.ai.schemas import (
    ChatRequestSchema,
    ChatResponseSchema,
)
from app.database.dependencies import get_db
from fastapi.responses import StreamingResponse
router = APIRouter(
    prefix="/ai",
    tags=["AI"],
)


@router.post(
    "/chat",
    response_model=ChatResponseSchema,
)
def chat(
    request: ChatRequestSchema,
    db: Session = Depends(get_db),
):
    engine = ConversationEngine(db)

    return engine.run(
        conversation_id=request.conversation_id,
        user_message=request.message,
    )


@router.post(
    "/chat/stream",
)
def stream_chat(
    request: ChatRequestSchema,
    db: Session = Depends(get_db),
):
    engine = ConversationEngine(db)

    return StreamingResponse(
    engine.stream(
        conversation_id=request.conversation_id,
        user_message=request.message,
    ),
    media_type="text/plain",
)