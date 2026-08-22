from abc import ABC, abstractmethod

from app.chunking.schemas import Chunk


class BaseChunker(ABC):
    """
    Base class for all chunkers.
    """

    @abstractmethod
    def chunk(
        self,
        text: str,
    ) -> list[Chunk]:
        """
        Split text into chunks.
        """
        raise NotImplementedError