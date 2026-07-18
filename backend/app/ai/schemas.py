from pydantic import BaseModel


class ChatRequestSchema(BaseModel):
    """
    Chat request.
    """

    conversation_id: int

    message: str


class ChatResponseSchema(BaseModel):
    """
    Chat response.
    """

    content: str

    model: str

    prompt_tokens: int

    completion_tokens: int

    total_tokens: int

    latency: float