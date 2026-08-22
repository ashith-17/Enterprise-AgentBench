from sentence_transformers import CrossEncoder

from app.reranking.base_reranker import (
    BaseReranker,
)
from app.reranking.schemas import (
    RerankQuery,
    RerankResult,
)


class FineTunedCrossEncoderReranker(
    BaseReranker,
):
    """
    Cross-encoder using the benchmark-fine-tuned
    Nimbus reranker checkpoint.
    """

    MODEL_PATH = (
        "evaluation_data/reranking/"
        "checkpoints/nimbus-reranker-v1"
    )

    def __init__(
        self,
        model_name: str | None = None,
    ):
        self._model_name = (
            model_name
            or self.MODEL_PATH
        )

        self.model = CrossEncoder(
            self._model_name,
        )

    def rerank(
        self,
        query: RerankQuery,
    ) -> list[RerankResult]:
        """
        Score candidate passages against the query
        and return the highest-scoring candidates.
        """

        if not query.query.strip():
            return []

        if not query.candidates:
            return []

        if query.top_k <= 0:
            return []

        pairs = [
            (
                query.query,
                candidate.text,
            )
            for candidate in query.candidates
        ]

        scores = self.model.predict(
            pairs,
        )

        scored_candidates = [
            (
                candidate,
                float(score),
            )
            for candidate, score in zip(
                query.candidates,
                scores,
            )
        ]

        scored_candidates.sort(
            key=lambda item: item[1],
            reverse=True,
        )

        top_candidates = (
            scored_candidates[
                :query.top_k
            ]
        )

        return [
            RerankResult(
                id=candidate.id,
                text=candidate.text,
                retrieval_score=(
                    candidate.retrieval_score
                ),
                rerank_score=score,
                metadata=dict(
                    candidate.metadata,
                ),
            )
            for candidate, score
            in top_candidates
        ]

    def model_name(self) -> str:
        return self._model_name