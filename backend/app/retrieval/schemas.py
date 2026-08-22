from dataclasses import dataclass, field


@dataclass
class RetrievalQuery:
    """
    Represents a semantic retrieval request.
    """

    query: str

    top_k: int = 5

    metadata_filter: dict | None = None

    project_id: int | None = None

    organization_id: int | None = None


@dataclass
class RetrievalResult:
    """
    Represents a retrieved document chunk.
    """

    id: str

    text: str

    score: float

    metadata: dict = field(
        default_factory=dict,
    )