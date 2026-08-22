from app.reranking.engine import (
    RerankerEngine,
)
from app.reranking.schemas import (
    RerankCandidate,
    RerankQuery,
)
from app.retrieval.schemas import (
    RetrievalResult,
)


class RerankingStage:
    """
    Reranks retrieved candidates for a query.
    """

    def __init__(
        self,
        reranker: str = "cross_encoder",
    ):
        self.engine = RerankerEngine(
            reranker=reranker,
        )

    def execute(
        self,
        query: str,
        results: list[RetrievalResult],
        *,
        top_k: int = 3,
    ):
        """
        Rerank retrieval results.
        """

        candidates = [
            RerankCandidate(
                id=result.id,
                text=result.text,
                retrieval_score=result.score,
                metadata=result.metadata,
            )
            for result in results
        ]

        return self.engine.rerank(
            RerankQuery(
                query=query,
                candidates=candidates,
                top_k=top_k,
            )
        )