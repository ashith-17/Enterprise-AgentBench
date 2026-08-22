from dataclasses import dataclass, field


@dataclass
class RerankQuery:
    """
    Represents a reranking request.
    """

    query: str

    candidates: list["RerankCandidate"]

    top_k: int = 3


@dataclass
class RerankCandidate:
    """
    Represents a candidate passage returned
    by the retrieval layer.
    """

    id: str

    text: str

    retrieval_score: float

    metadata: dict = field(
        default_factory=dict,
    )


@dataclass
class RerankResult:
    """
    Represents a candidate after reranking.
    """

    id: str

    text: str

    retrieval_score: float

    rerank_score: float

    metadata: dict = field(
        default_factory=dict,
    )