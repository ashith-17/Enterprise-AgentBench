from dataclasses import dataclass


@dataclass(frozen=True)
class ContextPolicy:
    """
    Controls how retrieved content is assembled.
    """

    max_chunks: int = 3

    max_characters: int = 6000

    include_scores: bool = False

    include_source_metadata: bool = True

    # ------------------------------------------
    # Context selection strategy
    #
    # ranked:
    #     Keep reranker order.
    #
    # diverse:
    #     Hard limit on chunks per document.
    #
    # soft_diverse:
    #     Apply a small penalty when selecting
    #     additional chunks from the same document.
    # ------------------------------------------

    selection_strategy: str = "ranked"

    max_chunks_per_document: int = 1

    diversity_penalty: float = 0.5