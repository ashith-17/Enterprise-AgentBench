from docx import Document

from app.document_processing.extractor import (
    DocumentExtractor,
)


class DOCXExtractor(DocumentExtractor):
    """
    Extract text from DOCX documents.
    """

    def extract(
        self,
        file_path: str,
    ) -> str:

        document = Document(file_path)

        paragraphs = []

        for paragraph in document.paragraphs:

            if paragraph.text.strip():

                paragraphs.append(
                    paragraph.text
                )

        return "\n".join(paragraphs)