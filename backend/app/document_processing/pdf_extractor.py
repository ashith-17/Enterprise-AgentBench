from pypdf import PdfReader

from app.document_processing.extractor import (
    DocumentExtractor,
)


class PDFExtractor(DocumentExtractor):
    """
    Extract text from PDF documents.
    """

    def extract(
        self,
        file_path: str,
    ) -> str:

        reader = PdfReader(file_path)

        pages = []

        for page in reader.pages:

            text = page.extract_text()

            if text:
                pages.append(text)

        return "\n".join(pages)