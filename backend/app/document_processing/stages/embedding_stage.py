from app.document_processing.result import (
    ProcessingResult,
)
from app.document_processing.stages.base_stage import (
    PipelineStage,
)

from app.embeddings.engine import (
    EmbeddingEngine,
)


class EmbeddingStage(PipelineStage):
    """
    Generate embeddings for all chunks.
    """

    def __init__(
        self,
    ):
        self.engine = EmbeddingEngine()

    def execute(
        self,
        result: ProcessingResult,
    ) -> ProcessingResult:

        if not result.chunks:
            return result

        texts = [
            chunk.text
            for chunk in result.chunks
        ]

        result.embeddings = (
            self.engine.embed_batch(
                texts,
            )
        )

        return result