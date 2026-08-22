from pathlib import Path

import chromadb

from app.vector_store.base_store import (
    BaseVectorStore,
)
from app.vector_store.schemas import (
    VectorMatch,
    VectorQuery,
    VectorRecord,
)


class ChromaVectorStore(
    BaseVectorStore,
):
    """
    ChromaDB implementation of the
    vector store interface.
    """

    DEFAULT_PATH = Path(
        "data/vector_store/chroma",
    )

    DEFAULT_COLLECTION = (
        "enterprise_agentbench"
    )

    def __init__(
        self,
        *,
        path: str | None = None,
        collection_name: str | None = None,
    ):
        storage_path = Path(
            path
            or self.DEFAULT_PATH,
        )

        storage_path.mkdir(
            parents=True,
            exist_ok=True,
        )

        self.client = (
            chromadb.PersistentClient(
                path=str(storage_path),
            )
        )

        self.collection = (
            self.client.get_or_create_collection(
                name=(
                    collection_name
                    or self.DEFAULT_COLLECTION
                ),
            )
        )

    def upsert(
        self,
        records: list[VectorRecord],
    ) -> None:
        """
        Insert or update vector records.
        """

        if not records:
            return

        self.collection.upsert(
            ids=[
                record.id
                for record in records
            ],
            embeddings=[
                record.vector
                for record in records
            ],
            documents=[
                record.text
                for record in records
            ],
            metadatas=[
                record.metadata
                for record in records
            ],
        )

    def query(
        self,
        query: VectorQuery,
    ) -> list[VectorMatch]:
        """
        Perform semantic vector search.
        """

        if query.top_k <= 0:
            return []

        query_arguments = {
            "query_embeddings": [
                query.vector,
            ],
            "n_results": query.top_k,
        }

        if query.metadata_filter:
            query_arguments["where"] = (
                query.metadata_filter
            )

        result = self.collection.query(
            **query_arguments,
        )

        ids = result.get(
            "ids",
            [[]],
        )[0]

        documents = result.get(
            "documents",
            [[]],
        )[0]

        distances = result.get(
            "distances",
            [[]],
        )[0]

        metadatas = result.get(
            "metadatas",
            [[]],
        )[0]

        matches: list[VectorMatch] = []

        for index, vector_id in enumerate(ids):
            distance = distances[index]

            matches.append(
                VectorMatch(
                    id=vector_id,
                    text=documents[index],
                    score=1.0 - distance,
                    metadata=(
                        metadatas[index]
                        or {}
                    ),
                )
            )

        return matches

    def delete(
        self,
        ids: list[str],
    ) -> None:
        """
        Delete vectors by ID.
        """

        if not ids:
            return

        self.collection.delete(
            ids=ids,
        )

    def get(
        self,
        ids: list[str],
    ) -> list[VectorRecord]:
        """
        Retrieve vectors by ID.
        """

        if not ids:
            return []

        result = self.collection.get(
            ids=ids,
            include=[
                "embeddings",
                "documents",
                "metadatas",
            ],
        )

        result_ids = result.get(
            "ids",
            [],
        )

        embeddings = result.get(
            "embeddings",
            [],
        )

        documents = result.get(
            "documents",
            [],
        )

        metadatas = result.get(
            "metadatas",
            [],
        )

        records: list[VectorRecord] = []

        for index, vector_id in enumerate(
            result_ids,
        ):
            vector = embeddings[index]

            if vector is None:
                continue

            vector = vector.tolist()

            records.append(
                VectorRecord(
                    id=vector_id,
                    vector=vector,
                    text=documents[index],
                    metadata=(
                        metadatas[index]
                        or {}
                    ),
                )
            )

        return records

    def count(
        self,
    ) -> int:
        """
        Return the number of stored vectors.
        """

        return self.collection.count()
    
    def list(
        self,
    ) -> list[VectorRecord]:
        """
        Return all stored vector records.
        """

        result = self.collection.get(
            include=[
                "embeddings",
                "documents",
                "metadatas",
            ],
        )

        result_ids = result.get(
            "ids",
            [],
        )

        embeddings = result.get(
            "embeddings",
            [],
        )

        documents = result.get(
            "documents",
            [],
        )

        metadatas = result.get(
            "metadatas",
            [],
        )

        records: list[VectorRecord] = []

        for index, vector_id in enumerate(
            result_ids,
        ):
            vector = embeddings[index]

            if vector is None:
                continue

            records.append(
                VectorRecord(
                    id=vector_id,
                    vector=vector,
                    text=documents[index],
                    metadata=(
                        metadatas[index]
                        or {}
                    ),
                )
            )

        return records