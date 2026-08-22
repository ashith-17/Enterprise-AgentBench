from app.vector_store.registry import (
    VectorStoreRegistry,
)
from app.vector_store.schemas import (
    VectorMatch,
    VectorQuery,
    VectorRecord,
)


class VectorEngine:
    """
    High-level interface for vector storage
    and semantic search.

    The engine is independent of the underlying
    vector database.
    """

    def __init__(
        self,
        store: str = "chroma",
    ):
        self.store = VectorStoreRegistry.get(
            store,
        )

    def upsert(
        self,
        records: list[VectorRecord],
    ) -> None:
        """
        Insert or update vector records.
        """

        self.store.upsert(
            records,
        )

    def query(
        self,
        query: VectorQuery,
    ) -> list[VectorMatch]:
        """
        Perform semantic vector search.
        """

        return self.store.query(
            query,
        )

    def delete(
        self,
        ids: list[str],
    ) -> None:
        """
        Delete vectors by ID.
        """

        self.store.delete(
            ids,
        )

    def get(
        self,
        ids: list[str],
    ) -> list[VectorRecord]:
        """
        Retrieve vectors by ID.
        """

        return self.store.get(
            ids,
        )

    def count(
        self,
    ) -> int:
        """
        Return the number of stored vectors.
        """

        return self.store.count()

    def list(
        self,
    ) -> list[VectorRecord]:
        """
        Return all stored vector records.
        """

        return self.store.list()