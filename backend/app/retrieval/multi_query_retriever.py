from app.retrieval.dense_retriever import (
    DenseRetriever,
)
from app.retrieval.schemas import (
    RetrievalQuery,
    RetrievalResult,
)


class MultiQueryRetriever:
    """
    Runs dense retrieval for multiple query variants,
    merges candidates, and removes duplicate chunks.

    The existing DenseRetriever owns the embedding and
    vector-store infrastructure, so this class reuses it
    instead of loading another embedding model.
    """

    def __init__(
        self,
        dense_retriever: DenseRetriever | None = None,
    ):
        self.dense_retriever = (
            dense_retriever
            or DenseRetriever()
        )

    def retrieve(
        self,
        query: RetrievalQuery,
        query_variants: list[str] | None = None,
        per_query_top_k: int = 5,
    ) -> list[RetrievalResult]:
        """
        Retrieve from the original query plus optional
        query variants and merge candidates by chunk ID.

        Each query uses the existing DenseRetriever.
        The best dense score for a duplicate chunk is kept.
        """

        if not query.query.strip():
            return []

        if query.top_k <= 0:
            return []

        if per_query_top_k <= 0:
            return []

        # ------------------------------------------
        # Build unique query list
        # ------------------------------------------

        variants = [
            query.query,
        ]

        if query_variants:
            for variant in query_variants:
                if not variant:
                    continue

                variant = variant.strip()

                if not variant:
                    continue

                if variant not in variants:
                    variants.append(
                        variant
                    )

        # ------------------------------------------
        # Merge candidates
        # ------------------------------------------

        merged: dict[
            str,
            RetrievalResult,
        ] = {}

        for variant in variants:

            variant_query = RetrievalQuery(
                query=variant,
                top_k=per_query_top_k,
                metadata_filter=(
                    query.metadata_filter
                ),
                project_id=query.project_id,
                organization_id=(
                    query.organization_id
                ),
            )

            results = (
                self.dense_retriever.retrieve(
                    variant_query,
                )
            )

            for result in results:

                existing = merged.get(
                    result.id
                )

                if (
                    existing is None
                    or result.score
                    > existing.score
                ):
                    merged[result.id] = result

        # ------------------------------------------
        # Sort merged candidates by best dense score
        # ------------------------------------------

        results = list(
            merged.values()
        )

        results.sort(
            key=lambda result: result.score,
            reverse=True,
        )

        return results[: query.top_k]