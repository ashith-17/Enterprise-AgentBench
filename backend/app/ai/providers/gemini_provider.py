from google import genai

from app.ai.base_provider import BaseLLMProvider
from app.ai.types import (
    ChatRequest,
    ChatResponse,
)
from app.core.config import settings


class GeminiProvider(BaseLLMProvider):
    """
    Google Gemini provider.
    """

    def __init__(self):
        self.client = genai.Client(
            api_key=settings.GEMINI_API_KEY,
        )

    def generate(
        self,
        request: ChatRequest,
    ) -> ChatResponse:

        # Convert OpenAI-style messages into Gemini prompt
        prompt = ""

        for message in request.messages:
            role = message["role"].capitalize()
            prompt += f"{role}: {message['content']}\n\n"

        response = self.client.models.generate_content(
            model=request.model,
            contents=prompt,
        )

        usage = getattr(response, "usage_metadata", None)

        return ChatResponse(
            content=response.text,
            model=request.model,
            prompt_tokens=getattr(
                usage,
                "prompt_token_count",
                0,
            ) if usage else 0,
            completion_tokens=getattr(
                usage,
                "candidates_token_count",
                0,
            ) if usage else 0,
            total_tokens=getattr(
                usage,
                "total_token_count",
                0,
            ) if usage else 0,
            latency=0.0,
        )