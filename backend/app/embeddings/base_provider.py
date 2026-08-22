from abc import ABC, abstractmethod

from app.embeddings.schemas import (
    Embedding,
)


class BaseEmbeddingProvider(ABC):
    """
    Base interface for embedding providers.
    """

    @abstractmethod
    def embed(
        self,
        text: str,
    ) -> Embedding:
        """
        Generate one embedding.
        """
        raise NotImplementedError

    @abstractmethod
    def embed_batch(
        self,
        texts: list[str],
    ) -> list[Embedding]:
        """
        Generate multiple embeddings.
        """
        raise NotImplementedError

    @abstractmethod
    def dimension(
        self,
    ) -> int:
        """
        Vector dimension.
        """
        raise NotImplementedError

    @abstractmethod
    def model_name(
        self,
    ) -> str:
        """
        Model identifier.
        """
        raise NotImplementedError