from app.context.policies import ContextPolicy
from app.context.schemas import (
    ContextSource,
    RetrievedContext,
)
from app.reranking.schemas import RerankResult


class ContextBuilder:
    """
    Builds a controlled context from reranked
    retrieval results.
    """

    def __init__(
        self,
        policy: ContextPolicy | None = None,
    ):
        self.policy = (
            policy
            or ContextPolicy()
        )

    def _select_results(
        self,
        results: list[RerankResult],
    ) -> list[RerankResult]:
        """
        Select results according to the configured
        context selection strategy.
        """

        if not results:
            return []

        # ------------------------------------------
        # Ranked control
        # ------------------------------------------

        if (
            self.policy.selection_strategy
            == "ranked"
        ):
            return results[
                : self.policy.max_chunks
            ]

        # ------------------------------------------
        # Hard diversity control
        # ------------------------------------------

        if (
            self.policy.selection_strategy
            == "diverse"
        ):
            selected: list[RerankResult] = []

            document_counts: dict[
                object,
                int,
            ] = {}

            for result in results:
                if (
                    len(selected)
                    >= self.policy.max_chunks
                ):
                    break

                document_id = (
                    result.metadata.get(
                        "document_id"
                    )
                )

                count = document_counts.get(
                    document_id,
                    0,
                )

                if (
                    count
                    >= self.policy.max_chunks_per_document
                ):
                    continue

                selected.append(result)

                document_counts[
                    document_id
                ] = count + 1

            return selected

        # ------------------------------------------
        # Soft diversity
        # ------------------------------------------

        if (
            self.policy.selection_strategy
            == "soft_diverse"
        ):
            remaining = list(results)

            selected: list[RerankResult] = []

            document_counts: dict[
                object,
                int,
            ] = {}

            while (
                remaining
                and len(selected)
                < self.policy.max_chunks
            ):
                best_result = None
                best_adjusted_score = None
                best_index = -1

                for index, result in enumerate(
                    remaining
                ):
                    document_id = (
                        result.metadata.get(
                            "document_id"
                        )
                    )

                    count = document_counts.get(
                        document_id,
                        0,
                    )

                    adjusted_score = (
                        result.rerank_score
                        - (
                            count
                            * self.policy.diversity_penalty
                        )
                    )

                    if (
                        best_adjusted_score
                        is None
                        or adjusted_score
                        > best_adjusted_score
                    ):
                        best_result = result
                        best_adjusted_score = (
                            adjusted_score
                        )
                        best_index = index

                if best_result is None:
                    break

                selected.append(
                    best_result
                )

                document_id = (
                    best_result.metadata.get(
                        "document_id"
                    )
                )

                document_counts[
                    document_id
                ] = (
                    document_counts.get(
                        document_id,
                        0,
                    )
                    + 1
                )

                remaining.pop(
                    best_index
                )

            return selected

        raise ValueError(
            "Unknown context selection strategy: "
            f"{self.policy.selection_strategy}"
        )

    def build(
        self,
        results: list[RerankResult],
    ) -> RetrievedContext:
        """
        Build the final retrieval context.
        """

        if not results:
            return RetrievedContext(
                text="",
            )

        selected = (
            self._select_results(
                results
            )
        )

        sources: list[ContextSource] = []

        sections: list[str] = []

        current_length = 0

        for index, result in enumerate(
            selected,
        ):
            text = result.text.strip()

            if not text:
                continue

            source = ContextSource(
                id=result.id,
                text=text,
                score=result.rerank_score,
                metadata=dict(
                    result.metadata,
                ),
            )

            candidate_section = (
                f"[Source {index + 1}]\n"
                f"{text}"
            )

            if self.policy.include_scores:
                candidate_section += (
                    f"\n[Relevance: "
                    f"{result.rerank_score:.4f}]"
                )

            if (
                current_length
                + len(candidate_section)
                > self.policy.max_characters
            ):
                break

            sources.append(
                source,
            )

            sections.append(
                candidate_section,
            )

            current_length += (
                len(candidate_section)
            )

        metadata = {
            "source_count": len(sources),
            "selection_strategy": (
                self.policy.selection_strategy
            ),
        }

        return RetrievedContext(
            text="\n\n".join(sections),
            sources=sources,
            metadata=metadata,
        )