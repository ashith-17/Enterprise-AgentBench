from pathlib import Path

from app.document_processing.docx_extractor import (
    DOCXExtractor,
)
from app.document_processing.pdf_extractor import (
    PDFExtractor,
)
from app.document_processing.txt_extractor import (
    TXTExtractor,
)


class ExtractorFactory:
    """
    Returns the correct extractor
    for a document.
    """

    @staticmethod
    def get(
        file_path: str,
    ):

        extension = (
            Path(file_path)
            .suffix
            .lower()
        )

        if extension == ".pdf":
            return PDFExtractor()

        if extension == ".docx":
            return DOCXExtractor()

        if extension == ".txt":
            return TXTExtractor()

        raise ValueError(
            f"Unsupported document type: {extension}"
        )