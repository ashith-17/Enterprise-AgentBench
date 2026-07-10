from app.ai.base_provider import BaseLLMProvider

class ProviderRegistry:
    """
    Registry for LLM providers.
    """

    _providers: dict[str, BaseLLMProvider] = {}

    @classmethod
    def register(
        cls,
        name: str,
        provider: BaseLLMProvider,
    ) -> None:

        cls._providers[name] = provider

    @classmethod
    def get(
        cls,
        name: str,
    ) -> BaseLLMProvider:

        if name not in cls._providers:
            raise ValueError(
                f"Provider '{name}' not registered."
            )

        return cls._providers[name]

    @classmethod
    def providers(
        cls,
    ) -> list[str]:

        return list(cls._providers.keys())