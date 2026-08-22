from app.document_processing.extractor import (
    DocumentExtractor,
)


class TXTExtractor(DocumentExtractor):
    """
    Extract text from plain text files.
    """

    def extract(
        self,
        file_path: str,
    ) -> str:
        """
        Read a UTF-8 text file and remove a possible
        UTF-8 BOM from the beginning.
        """

        with open(
            file_path,
            "r",
            encoding="utf-8-sig",
        ) as file:
            return file.read()