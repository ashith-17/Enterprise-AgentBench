import hashlib

from app.document_processing.result import (
    ProcessingResult,
)
from app.document_processing.stages.base_stage import (
    PipelineStage,
)
from app.vector_store.engine import (
    VectorEngine,
)
from app.vector_store.schemas import (
    VectorRecord,
)


class VectorStoreStage(PipelineStage):
    """
    Store document chunk embeddings
    in the configured vector store.
    """

    def __init__(
        self,
    ):
        self.engine = VectorEngine()

    def execute(
        self,
        result: ProcessingResult,
    ) -> ProcessingResult:
        """
        Validate and store document embeddings.
        """

        if not result.chunks:
            return result

        if not result.embeddings:
            return result

        if len(result.chunks) != len(
            result.embeddings,
        ):
            raise ValueError(
                "Number of chunks and embeddings "
                "must be identical."
            )

        self._validate_embeddings(
            result,
        )

        records: list[VectorRecord] = []

        for chunk, embedding in zip(
            result.chunks,
            result.embeddings,
        ):
            vector_id = self._build_vector_id(
                result.storage_path,
                chunk.index,
            )

            metadata = {
                **result.metadata,
                **chunk.metadata,
                "storage_path": (
                    result.storage_path
                ),
                "chunk_index": chunk.index,
                "document_id": result.document_id,
                "project_id": result.project_id,
                "organization_id": result.organization_id,
                "embedding_model": (
                    embedding.model
                ),
                "embedding_provider": (
                    embedding.provider
                ),
                "embedding_dimension": (
                    embedding.dimension
                ),
            }

            records.append(
                VectorRecord(
                    id=vector_id,
                    vector=embedding.vector,
                    text=chunk.text,
                    metadata=metadata,
                )
            )

        self.engine.upsert(
            records,
        )

        result.vector_ids = [
            record.id
            for record in records
        ]

        return result

    @staticmethod
    def _validate_embeddings(
        result: ProcessingResult,
    ) -> None:
        """
        Validate embedding consistency.
        """

        first_embedding = (
            result.embeddings[0]
        )

        expected_dimension = (
            first_embedding.dimension
        )

        expected_model = (
            first_embedding.model
        )

        expected_provider = (
            first_embedding.provider
        )

        for index, embedding in enumerate(
            result.embeddings,
        ):
            actual_dimension = len(
                embedding.vector,
            )

            if actual_dimension != (
                embedding.dimension
            ):
                raise ValueError(
                    "Embedding dimension mismatch "
                    f"at index {index}: "
                    f"declared={embedding.dimension}, "
                    f"actual={actual_dimension}."
                )

            if embedding.dimension != (
                expected_dimension
            ):
                raise ValueError(
                    "Embedding dimension is "
                    "inconsistent across the batch: "
                    f"expected={expected_dimension}, "
                    f"received={embedding.dimension} "
                    f"at index {index}."
                )

            if embedding.model != (
                expected_model
            ):
                raise ValueError(
                    "Embedding model is "
                    "inconsistent across the batch: "
                    f"expected={expected_model}, "
                    f"received={embedding.model} "
                    f"at index {index}."
                )

            if embedding.provider != (
                expected_provider
            ):
                raise ValueError(
                    "Embedding provider is "
                    "inconsistent across the batch: "
                    f"expected={expected_provider}, "
                    f"received={embedding.provider} "
                    f"at index {index}."
                )

    @staticmethod
    def _build_vector_id(
        storage_path: str,
        chunk_index: int,
    ) -> str:

        value = (
            f"{storage_path}:{chunk_index}"
        )

        return hashlib.sha256(
            value.encode("utf-8"),
        ).hexdigest()