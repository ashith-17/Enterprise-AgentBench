from dataclasses import dataclass, field


@dataclass
class VectorRecord:
    """
    Represents one vector stored in a vector database.
    """

    id: str

    vector: list[float]

    text: str

    metadata: dict = field(
        default_factory=dict,
    )


@dataclass
class VectorQuery:
    """
    Represents a semantic vector search request.
    """

    vector: list[float]

    top_k: int = 5

    metadata_filter: dict | None = None


@dataclass
class VectorMatch:
    """
    Represents one result returned by vector search.
    """

    id: str

    text: str

    score: float

    metadata: dict = field(
        default_factory=dict,
    )