from dataclasses import dataclass, field


@dataclass
class ChatRequest:
    """
    Normalized chat request.
    """

    messages: list[dict]

    model: str

    temperature: float = 0.7


@dataclass
class ChatResponse:
    """
    Normalized chat response.
    """

    content: str

    model: str

    prompt_tokens: int

    completion_tokens: int

    total_tokens: int

    latency: float

    sources: list[dict] = field(
        default_factory=list,
    )