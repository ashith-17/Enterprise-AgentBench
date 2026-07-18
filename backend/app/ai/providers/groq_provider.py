import time

from openai import OpenAI

from app.ai.base_provider import BaseLLMProvider
from app.ai.types import ChatRequest, ChatResponse
from app.core.config import settings


class GroqProvider(BaseLLMProvider):
    """
    Groq LLM provider.
    """

    def __init__(self):
        self.client = OpenAI(
            api_key=settings.GROQ_API_KEY,
            base_url="https://api.groq.com/openai/v1",
        )

    def generate(
        self,
        request: ChatRequest,
    ) -> ChatResponse:

        start = time.perf_counter()

        response = self.client.chat.completions.create(
            model=request.model,
            messages=request.messages,
            temperature=request.temperature,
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
       
    def stream_generate(
        self,
        request: ChatRequest,
    ):
        """
        Stream response chunks from Groq.
        """

        stream = self.client.chat.completions.create(
           model=request.model,
           messages=request.messages,
           temperature=request.temperature,
           stream=True,
        )
        for chunk in stream:
            if (
              chunk.choices
              and chunk.choices[0].delta.content
            ):
              yield chunk.choices[0].delta.content