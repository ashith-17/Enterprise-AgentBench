from pydantic import BaseModel
from pydantic import ConfigDict


class MessageCreateRequest(BaseModel):
    """
    Create a message.
    """

    conversation_id: int
    role: str = "user"
    content: str


class MessageUpdateRequest(BaseModel):
    """
    Update a message.
    """

    content: str


class MessageResponse(BaseModel):
    """
    Message response.
    """

    model_config = ConfigDict(
        from_attributes=True,
    )

    id: int
    conversation_id: int
    role: str
    content: str

    model_name: str | None

    prompt_tokens: int
    completion_tokens: int
    total_tokens: int

    latency: float | None

    is_active: bool