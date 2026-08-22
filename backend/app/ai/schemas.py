from pydantic import BaseModel, Field


class ChatRequestSchema(BaseModel):
    """
    Chat request.
    """

    conversation_id: int

    message: str

    use_rag: bool = False

    rag_top_k: int = Field(
        default=5,
        ge=1,
        le=20,
    )

    rag_rerank_top_k: int = Field(
        default=3,
        ge=1,
        le=10,
    )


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

    sources: list[dict] = Field(
        default_factory=list,
    )