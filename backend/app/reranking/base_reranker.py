from abc import ABC, abstractmethod

from app.reranking.schemas import (
    RerankQuery,
    RerankResult,
)


class BaseReranker(ABC):
    """
    Abstract interface for reranking strategies.
    """

    @abstractmethod
    def rerank(
        self,
        query: RerankQuery,
    ) -> list[RerankResult]:
        """
        Rerank candidate passages for a query.
        """
        raise NotImplementedError