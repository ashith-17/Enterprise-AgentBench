from dataclasses import dataclass


@dataclass(frozen=True)
class RetrievalConfidencePolicy:
    """
    Controls whether retrieved evidence is considered
    strong enough to pass to the generation layer.
    """

    minimum_rerank_score: float | None = None

    minimum_score_margin: float | None = None

    minimum_sources: int = 1


@dataclass(frozen=True)
class RetrievalConfidenceResult:
    """
    Result of evaluating retrieval confidence.
    """

    confident: bool

    top_score: float | None

    second_score: float | None

    score_margin: float | None

    source_count: int

    reasons: list[str]


class RetrievalConfidenceEvaluator:
    """
    Evaluates whether reranked evidence is strong
    enough to be passed to the generation layer.

    This class deliberately uses multiple signals
    rather than relying on a single reranker score.
    """

    def __init__(
        self,
        policy: RetrievalConfidencePolicy | None = None,
    ):
        self.policy = (
            policy
            or RetrievalConfidencePolicy()
        )

    def evaluate(
        self,
        *,
        scores: list[float],
    ) -> RetrievalConfidenceResult:
        """
        Evaluate reranker confidence.

        Scores must be ordered from highest to lowest.
        """

        if not scores:
            return RetrievalConfidenceResult(
                confident=False,
                top_score=None,
                second_score=None,
                score_margin=None,
                source_count=0,
                reasons=[
                    "no_retrieved_scores",
                ],
            )

        top_score = scores[0]

        second_score = (
            scores[1]
            if len(scores) >= 2
            else None
        )

        score_margin = (
            top_score - second_score
            if second_score is not None
            else None
        )

        source_count = len(scores)

        reasons: list[str] = []

        # ------------------------------------------
        # Minimum source count
        # ------------------------------------------

        if (
            source_count
            < self.policy.minimum_sources
        ):
            reasons.append(
                "insufficient_sources"
            )

        # ------------------------------------------
        # Minimum top score
        # ------------------------------------------

        if (
            self.policy.minimum_rerank_score
            is not None
            and top_score
            < self.policy.minimum_rerank_score
        ):
            reasons.append(
                "top_score_below_threshold"
            )

        # ------------------------------------------
        # Minimum score margin
        # ------------------------------------------

        if (
            self.policy.minimum_score_margin
            is not None
        ):
            if score_margin is None:
                reasons.append(
                    "score_margin_unavailable"
                )

            elif (
                score_margin
                < self.policy.minimum_score_margin
            ):
                reasons.append(
                    "score_margin_below_threshold"
                )

        return RetrievalConfidenceResult(
            confident=(
                len(reasons) == 0
            ),
            top_score=top_score,
            second_score=second_score,
            score_margin=score_margin,
            source_count=source_count,
            reasons=reasons,
        )