from dataclasses import dataclass, field

from app.context.schemas import RetrievedContext


@dataclass
class RAGQuery:
    """
    Represents a retrieval-augmented generation request.
    """

    query: str

    top_k: int = 10

    rerank_top_k: int = 10

    project_id: int | None = None

    organization_id: int | None = None

    metadata_filter: dict | None = None

    use_multi_query: bool = False

    query_variants: list[str] | None = None

    per_query_top_k: int = 5


@dataclass
class RAGResult:
    """
    Represents the retrieval portion of a RAG operation.
    """

    query: str

    context: RetrievedContext

    metadata: dict = field(
        default_factory=dict,
    )