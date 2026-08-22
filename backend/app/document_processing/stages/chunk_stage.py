from app.chunking.factory import (
    ChunkerFactory,
)
from app.document_processing.result import (
    ProcessingResult,
)
from app.document_processing.stages.base_stage import (
    PipelineStage,
)


class ChunkStage(PipelineStage):
    """
    Split extracted text into chunks.
    """

    def execute(
        self,
        result: ProcessingResult,
    ) -> ProcessingResult:

        chunker = ChunkerFactory.get()

        result.chunks = chunker.chunk(
            result.text,
        )

        return result