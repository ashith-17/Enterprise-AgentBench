from app.chunking.recursive_chunker import (
    RecursiveChunker,
)


class ChunkerFactory:
    """
    Returns the configured chunker.
    """

    @staticmethod
    def get():

        return RecursiveChunker()