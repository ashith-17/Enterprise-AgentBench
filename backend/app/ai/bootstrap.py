from app.ai.providers.openai_provider import OpenAIProvider
from app.ai.registry import ProviderRegistry

ProviderRegistry.register(
    "openai",
    OpenAIProvider(),
)