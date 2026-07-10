from app.ai.registry import ProviderRegistry
from app.ai.types import (
    ChatRequest,
    ChatResponse,
)


class ConversationEngine:
    """
    AI orchestration engine.
    """

    def __init__(
        self,
        provider_name: str,
    ):
        self.provider = ProviderRegistry.get(
            provider_name,
        )

    def generate(
        self,
        request: ChatRequest,
    ) -> ChatResponse:

        return self.provider.generate(
            request,
        )