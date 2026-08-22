from app.chunking.base_chunker import (
    BaseChunker,
)
from app.chunking.schemas import Chunk


class RecursiveChunker(BaseChunker):
    """
    Recursive text chunker.
    """

    def __init__(
        self,
        chunk_size: int = 1000,
        chunk_overlap: int = 200,
    ):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def chunk(
        self,
        text: str,
    ) -> list[Chunk]:

        if not text.strip():
            return []

        pieces = self._split_recursive(
            text,
        )

        chunks: list[Chunk] = []

        for index, piece in enumerate(
            pieces,
        ):
            chunks.append(
                Chunk(
                    text=piece,
                    index=index,
                )
            )

        return chunks

    def _split_recursive(
        self,
        text: str,
    ) -> list[str]:

        if len(text) <= self.chunk_size:
            return [text]

        separators = [
            "\n\n",
            "\n",
            ". ",
            " ",
        ]

        for separator in separators:

            parts = text.split(separator)

            if len(parts) == 1:
                continue

            chunks = []

            current = ""

            for part in parts:

                candidate = (
                    current
                    + separator
                    + part
                    if current
                    else part
                )

                if len(candidate) <= self.chunk_size:

                    current = candidate

                else:

                    if current:

                        chunks.append(
                            current
                        )

                    current = part

            if current:

                chunks.append(
                    current
                )

            if all(
                len(chunk) <= self.chunk_size
                for chunk in chunks
            ):
                return chunks

        return [
            text[
                i:i + self.chunk_size
            ]
            for i in range(
                0,
                len(text),
                self.chunk_size,
            )
        ]