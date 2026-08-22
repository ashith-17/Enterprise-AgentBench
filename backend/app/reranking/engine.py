from app.reranking.registry import RerankerRegistry
from app.reranking.schemas import (
    RerankQuery,
    RerankResult,
)


class RerankerEngine:
    """
    High-level reranking engine.
    """

    def __init__(
        self,
        reranker: str = "cross_encoder",
    ):
        self.reranker_name = reranker

        self.reranker = (
            RerankerRegistry.get(
                reranker,
            )
        )

    def rerank(
        self,
        query: RerankQuery,
    ) -> list[RerankResult]:
        return self.reranker.rerank(
            query,
        )