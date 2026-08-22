from app.embeddings.engine import (
    EmbeddingEngine,
)
from app.retrieval.base_retriever import (
    BaseRetriever,
)
from app.retrieval.schemas import (
    RetrievalQuery,
    RetrievalResult,
)
from app.vector_store.engine import (
    VectorEngine,
)
from app.vector_store.schemas import (
    VectorQuery,
)


class DenseRetriever(BaseRetriever):
    """
    Dense semantic retriever.

    Converts the user's query into an embedding
    and searches the configured vector store.
    """

    def __init__(
        self,
        embedding_provider: str = "huggingface",
        vector_store: str = "chroma",
    ):
        self.embedding_engine = EmbeddingEngine(
            provider=embedding_provider,
        )

        self.vector_engine = VectorEngine(
            store=vector_store,
        )

    def retrieve(
        self,
        query: RetrievalQuery,
    ) -> list[RetrievalResult]:
        """
        Retrieve semantically similar chunks.
        """

        if not query.query.strip():
            return []

        if query.top_k <= 0:
            return []

        embedding = self.embedding_engine.embed(
            query.query,
        )

        metadata_filter = self._build_metadata_filter(
            query,
        )

        vector_query = VectorQuery(
            vector=embedding.vector,
            top_k=query.top_k,
            metadata_filter=metadata_filter,
        )

        matches = self.vector_engine.query(
            vector_query,
        )

        return [
            RetrievalResult(
                id=match.id,
                text=match.text,
                score=match.score,
                metadata=match.metadata,
            )
            for match in matches
        ]

    @staticmethod
    def _build_metadata_filter(
        query: RetrievalQuery,
    ) -> dict | None:
        """
        Build a Chroma-compatible metadata filter.

        Multiple conditions are combined using $and.
        """

        conditions: list[dict] = []

        # ------------------------------------------
        # Generic metadata filters
        # ------------------------------------------

        if query.metadata_filter:
            for key, value in (
                query.metadata_filter.items()
            ):
                conditions.append(
                    {
                        key: (
                            value
                            if isinstance(value, dict)
                            else {"$eq": value}
                        )
                    }
                )

        # ------------------------------------------
        # Enterprise scope filters
        # ------------------------------------------

        if query.project_id is not None:
            conditions.append(
                {
                    "project_id": {
                        "$eq": query.project_id,
                    }
                }
            )

        if query.organization_id is not None:
            conditions.append(
                {
                    "organization_id": {
                        "$eq": query.organization_id,
                    }
                }
            )

        # ------------------------------------------
        # No filtering
        # ------------------------------------------

        if not conditions:
            return None

        # ------------------------------------------
        # Single condition
        # ------------------------------------------

        if len(conditions) == 1:
            return conditions[0]

        # ------------------------------------------
        # Multiple conditions
        # ------------------------------------------

        return {
            "$and": conditions,
        }