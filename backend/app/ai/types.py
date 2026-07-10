from dataclasses import dataclass


@dataclass
class ChatRequest:
    """
    Normalized chat request.
    """

    system_prompt: str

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