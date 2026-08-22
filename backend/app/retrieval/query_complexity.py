from dataclasses import dataclass


@dataclass(frozen=True)
class QueryComplexity:
    """
    Lightweight structural analysis of a user query.
    """

    is_multi_part: bool

    is_comparison: bool

    is_relationship: bool

    trigger_multi_query: bool


class QueryComplexityAnalyzer:
    """
    Detects queries that may benefit from
    broader candidate generation.

    This is intentionally deterministic and cheap.
    """

    COMPARISON_TERMS = (
        "compare",
        "comparison",
        "difference",
        "differences",
        "versus",
        "vs",
    )

    RELATIONSHIP_TERMS = (
        "relationship",
        "relate",
        "related",
        "how does",
        "how do",
        "how is",
        "how are",
    )

    def analyze(
        self,
        question: str,
    ) -> QueryComplexity:
        text = question.strip().lower()

        if not text:
            return QueryComplexity(
                is_multi_part=False,
                is_comparison=False,
                is_relationship=False,
                trigger_multi_query=False,
            )

        is_multi_part = (
            " and " in text
            or ";" in text
            or " as well as " in text
        )

        is_comparison = any(
            term in text
            for term in self.COMPARISON_TERMS
        )

        is_relationship = any(
            term in text
            for term in self.RELATIONSHIP_TERMS
        )

        trigger = (
            is_multi_part
            or is_comparison
            or is_relationship
        )

        return QueryComplexity(
            is_multi_part=is_multi_part,
            is_comparison=is_comparison,
            is_relationship=is_relationship,
            trigger_multi_query=trigger,
        )