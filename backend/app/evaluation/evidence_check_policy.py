from dataclasses import dataclass


@dataclass(frozen=True)
class EvidenceCheckPolicy:
    """
    Controls when the evidence-sufficiency LLM judge
    should be invoked.

    These thresholds are only for deciding whether
    to CHECK evidence. They are NOT abstention
    thresholds.
    """

    minimum_rerank_score: float = 0.0

    minimum_score_margin: float = 1.0

    always_check_multi_query: bool = True
