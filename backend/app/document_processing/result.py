from dataclasses import dataclass, field

from app.chunking.schemas import Chunk
from app.embeddings.schemas import Embedding


@dataclass
class ProcessingResult:
    """
    Shared object flowing through the
    document processing pipeline.
    """

    storage_path: str

    document_id: int | None = None

    project_id: int | None = None

    organization_id: int | None = None

    text: str = ""

    chunks: list[Chunk] = field(
        default_factory=list,
    )

    embeddings: list[Embedding] = field(
        default_factory=list,
    )

    vector_ids: list[str] = field(
        default_factory=list,
    )

    metadata: dict = field(
        default_factory=dict,
    )