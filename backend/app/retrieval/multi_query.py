from dataclasses import dataclass

from app.retrieval.engine import RetrievalEngine
from app.retrieval.schemas import (
    RetrievalQuery,
    RetrievalResult,
)


@dataclass
class MultiQueryResult:
    """
    Result of multi-query retrieval.

    Contains the original query, the expanded queries,
    and the merged/deduplicated retrieval candidates.
    """

    original_query: str

    queries: list[str]

    results: list[RetrievalResult]


class MultiQueryRetriever:
    """
    Performs retrieval for multiple related queries,
    then merges and deduplicates the candidates.

    This class does NOT perform reranking.

    Intended pipeline:

        original query
            ↓
        multiple retrieval queries
            ↓
        dense retrieval for each query
            ↓
        merge + deduplicate
            ↓
        reranker
    """

    def __init__(
        self,
        retrieval_engine: RetrievalEngine | None = None,
    ):
        self.retrieval_engine = (
            retrieval_engine
            or RetrievalEngine()
        )

    def retrieve(
        self,
        *,
        query: str,
        queries: list[str] | None = None,
        top_k_per_query: int = 5,
        project_id: int | None = None,
        organization_id: int | None = None,
        metadata_filter: dict | None = None,
    ) -> MultiQueryResult:
        """
        Retrieve candidates for the original query
        and optional additional query formulations.

        The original query is always included.

        Duplicate chunks are merged by vector ID.
        The strongest retrieval score for each chunk
        is preserved.
        """

        if not query.strip():
            return MultiQueryResult(
                original_query=query,
                queries=[],
                results=[],
            )

        if top_k_per_query <= 0:
            raise ValueError(
                "top_k_per_query must be greater than zero."
            )

        # ------------------------------------------
        # Build query list
        # ------------------------------------------

        retrieval_queries: list[str] = [
            query.strip()
        ]

        if queries:
            for candidate_query in queries:
                cleaned_query = (
                    candidate_query.strip()
                )

                if not cleaned_query:
                    continue

                if cleaned_query in retrieval_queries:
                    continue

                retrieval_queries.append(
                    cleaned_query
                )

        # ------------------------------------------
        # Retrieve for every query
        # ------------------------------------------

        merged: dict[
            str,
            RetrievalResult,
        ] = {}

        for retrieval_query in (
            retrieval_queries
        ):
            results = (
                self.retrieval_engine.retrieve(
                    RetrievalQuery(
                        query=retrieval_query,
                        top_k=top_k_per_query,
                        project_id=project_id,
                        organization_id=(
                            organization_id
                        ),
                        metadata_filter=(
                            metadata_filter
                        ),
                    )
                )
            )

            for result in results:
                existing = merged.get(
                    result.id
                )

                # ----------------------------------
                # Keep the strongest retrieval score
                # for duplicate chunks.
                # ----------------------------------

                if (
                    existing is None
                    or result.score
                    > existing.score
                ):
                    merged[result.id] = (
                        result
                    )

        # ------------------------------------------
        # Sort by retrieval score
        # ------------------------------------------

        merged_results = sorted(
            merged.values(),
            key=lambda result: result.score,
            reverse=True,
        )

        return MultiQueryResult(
            original_query=query,
            queries=retrieval_queries,
            results=merged_results,
        )