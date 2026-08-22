from app.document_processing.factory import (
    ExtractorFactory,
)
from app.document_processing.result import (
    ProcessingResult,
)
from app.document_processing.stages.base_stage import (
    PipelineStage,
)


class ExtractStage(PipelineStage):
    """
    Extract text from a stored document.
    """

    def execute(
        self,
        result: ProcessingResult,
    ) -> ProcessingResult:

        extractor = ExtractorFactory.get(
            result.storage_path,
        )

        result.text = extractor.extract(
            result.storage_path,
        )

        return result