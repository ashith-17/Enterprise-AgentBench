import time

from openai import OpenAI

from app.ai.base_provider import BaseLLMProvider
from app.ai.types import (
    ChatRequest,
    ChatResponse,
)
from app.core.config import settings


class OpenAIProvider(BaseLLMProvider):
    """
    OpenAI-compatible provider.
    """

    def __init__(self):

        self.client = OpenAI(
            api_key=settings.OPENAI_API_KEY,
            base_url=settings.OPENAI_BASE_URL,
        )

    def generate(
        self,
        request: ChatRequest,
    ) -> ChatResponse:

        start = time.perf_counter()

        response = self.client.chat.completions.create(
            model=request.model,
            temperature=request.temperature,
            messages=request.messages
        )

        latency = time.perf_counter() - start

        usage = response.usage

        return ChatResponse(
            content=response.choices[0].message.content,
            model=request.model,
            prompt_tokens=usage.prompt_tokens,
            completion_tokens=usage.completion_tokens,
            total_tokens=usage.total_tokens,
            latency=latency,
        )