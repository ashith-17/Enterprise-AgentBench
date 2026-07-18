from app.ai.providers.groq_provider import GroqProvider
from app.ai.registry import ProviderRegistry


def register_providers():

    if "groq" not in ProviderRegistry.providers():
        ProviderRegistry.register(
            "groq",
            GroqProvider(),
        )