from app.document_processing.result import (
    ProcessingResult,
)

from app.document_processing.stages.extract_stage import (
    ExtractStage,
)

from app.document_processing.stages.chunk_stage import (
    ChunkStage,
)

from app.document_processing.stages.embedding_stage import (
    EmbeddingStage,
)

from app.document_processing.stages.vector_store_stage import (
    VectorStoreStage,
)


class DocumentPipeline:
    """
    Executes the document processing pipeline.
    """

    def __init__(
        self,
    ):
        self.stages = [
            ExtractStage(),
            ChunkStage(),
            EmbeddingStage(),
            VectorStoreStage(),
        ]

    def process(
        self,
        storage_path: str,
        *,
        document_id: int | None = None,
        project_id: int | None = None,
        organization_id: int | None = None,
    ) -> ProcessingResult:
        """
        Process a stored document through all stages.
        """

        result = ProcessingResult(
            storage_path=storage_path,
            document_id=document_id,
            project_id=project_id,
            organization_id=organization_id,
        )

        for stage in self.stages:
            result = stage.execute(
                result,
            )

        return result