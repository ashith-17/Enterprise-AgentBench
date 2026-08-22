from app.embeddings.base_provider import (
    BaseEmbeddingProvider,
)
from app.embeddings.huggingface_provider import (
    HuggingFaceEmbeddingProvider,
)


class EmbeddingRegistry:
    """
    Registry of embedding providers.
    """

    _providers: dict[
        str,
        type[BaseEmbeddingProvider],
    ] = {}

    @classmethod
    def register(
        cls,
        name: str,
        provider: type[BaseEmbeddingProvider],
    ) -> None:

        cls._providers[name] = provider

    @classmethod
    def get(
        cls,
        name: str,
    ) -> BaseEmbeddingProvider:

        if name not in cls._providers:
            raise ValueError(
                f"Unknown embedding provider: {name}"
            )

        return cls._providers[name]()

    @classmethod
    def available(
        cls,
    ) -> list[str]:

        return list(
            cls._providers.keys()
        )


EmbeddingRegistry.register(
    "huggingface",
    HuggingFaceEmbeddingProvider,
)