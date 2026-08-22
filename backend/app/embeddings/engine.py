from app.embeddings.config import (
    EmbeddingConfig,
)
from app.embeddings.registry import (
    EmbeddingRegistry,
)
from app.embeddings.schemas import (
    Embedding,
)


class EmbeddingEngine:
    """
    High-level embedding engine.

    Handles provider selection and
    delegates embedding generation.
    """

    def __init__(
        self,
        provider: str = "huggingface",
    ):
        self.provider_name = provider

        self.provider = (
            EmbeddingRegistry.get(
                provider,
            )
        )

    def embed(
        self,
        text: str,
    ) -> Embedding:

        return self.provider.embed(
            text,
        )

    def embed_batch(
        self,
        texts: list[str],
    ) -> list[Embedding]:

        return self.provider.embed_batch(
            texts,
        )

    def dimension(
        self,
    ) -> int:

        return self.provider.dimension()

    def model_name(
        self,
    ) -> str:

        return self.provider.model_name()

    def config(
        self,
    ) -> EmbeddingConfig:
        """
        Return the configuration of the
        active embedding provider.
        """

        return EmbeddingConfig(
            provider=self.provider_name,
            model=self.model_name(),
            dimension=self.dimension(),
        )