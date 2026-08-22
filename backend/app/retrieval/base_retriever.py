from abc import ABC, abstractmethod

from app.retrieval.schemas import (
    RetrievalQuery,
    RetrievalResult,
)


class BaseRetriever(ABC):
    """
    Abstract interface for retrieval strategies.
    """

    @abstractmethod
    def retrieve(
        self,
        query: RetrievalQuery,
    ) -> list[RetrievalResult]:
        """
        Retrieve the most relevant document chunks.
        """
        raise NotImplementedError