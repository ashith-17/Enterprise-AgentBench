from app.retrieval.registry import RetrievalRegistry
from app.retrieval.schemas import (
    RetrievalQuery,
    RetrievalResult,
)


class RetrievalEngine:
    """
    High-level retrieval engine.

    Selects and delegates to the configured
    retrieval strategy.
    """

    def __init__(
        self,
        retriever: str = "dense",
    ):
        self.retriever_name = retriever

        self.retriever = RetrievalRegistry.get(
            retriever,
        )

    def retrieve(
        self,
        query: RetrievalQuery,
    ) -> list[RetrievalResult]:
        return self.retriever.retrieve(
            query,
        )