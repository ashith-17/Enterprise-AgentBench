from abc import ABC, abstractmethod

from app.document_processing.result import (
    ProcessingResult,
)


class PipelineStage(ABC):
    """
    Base class for every document processing stage.
    """

    @abstractmethod
    def execute(
        self,
        result: ProcessingResult,
    ) -> ProcessingResult:
        """
        Execute the stage.
        """
        raise NotImplementedError