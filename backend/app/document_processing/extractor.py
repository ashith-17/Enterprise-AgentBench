from abc import ABC, abstractmethod


class DocumentExtractor(ABC):
    """
    Base class for all document extractors.
    """

    @abstractmethod
    def extract(
        self,
        file_path: str,
    ) -> str:
        """
        Extract text from a document.
        """
        raise NotImplementedError