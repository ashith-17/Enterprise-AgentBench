from abc import ABC, abstractmethod

from app.vector_store.schemas import (
    VectorMatch,
    VectorQuery,
    VectorRecord,
)


class BaseVectorStore(ABC):
    """
    Abstract interface for vector storage backends.
    """

    @abstractmethod
    def upsert(
        self,
        records: list[VectorRecord],
    ) -> None:
        """
        Insert or update vector records.
        """
        raise NotImplementedError

    @abstractmethod
    def query(
        self,
        query: VectorQuery,
    ) -> list[VectorMatch]:
        """
        Perform semantic vector search.
        """
        raise NotImplementedError

    @abstractmethod
    def delete(
        self,
        ids: list[str],
    ) -> None:
        """
        Delete vectors by ID.
        """
        raise NotImplementedError

    @abstractmethod
    def get(
        self,
        ids: list[str],
    ) -> list[VectorRecord]:
        """
        Retrieve vectors by ID.
        """
        raise NotImplementedError

    @abstractmethod
    def count(
        self,
    ) -> int:
        """
        Return number of stored vectors.
        """
        raise NotImplementedError
    
    @abstractmethod
    def list(
        self,
    ) -> list[VectorRecord]:
        """
        Return all stored vector records.
        """
        raise NotImplementedError