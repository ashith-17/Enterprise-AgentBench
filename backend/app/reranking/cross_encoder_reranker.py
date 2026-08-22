from sentence_transformers import CrossEncoder

from app.reranking.base_reranker import (
    BaseReranker,
)
from app.reranking.schemas import (
    RerankQuery,
    RerankResult,
)


class CrossEncoderReranker(
    BaseReranker,
):
    """
    Cross-encoder reranker using a local
    Hugging Face Sentence Transformers model.
    """

    DEFAULT_MODEL = (
        "cross-encoder/ms-marco-MiniLM-L-6-v2"
    )

    def __init__(
        self,
        model_name: str | None = None,
    ):
        self._model_name = (
            model_name
            or self.DEFAULT_MODEL
        )

        self.model = CrossEncoder(
            self._model_name,
        )

    def rerank(
        self,
        query: RerankQuery,
    ) -> list[RerankResult]:
        """
        Score candidate passages against
        the query and return the top results.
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

        top_candidates = scored_candidates[
            :query.top_k
        ]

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
        """
        Return the reranker model identifier.
        """

        return self._model_name