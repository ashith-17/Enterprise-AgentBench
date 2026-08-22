import math


def recall_at_k(
    retrieved_ids: list[str],
    relevant_ids: set[str],
    k: int,
) -> float:
    """
    Fraction of relevant items retrieved in top-k.
    """

    if not relevant_ids:
        return 0.0

    if k <= 0:
        return 0.0

    top_k = retrieved_ids[:k]

    hits = sum(
        1
        for item_id in top_k
        if item_id in relevant_ids
    )

    return hits / len(relevant_ids)


def precision_at_k(
    retrieved_ids: list[str],
    relevant_ids: set[str],
    k: int,
) -> float:
    """
    Fraction of top-k retrieved items that are relevant.
    """

    if k <= 0:
        return 0.0

    top_k = retrieved_ids[:k]

    if not top_k:
        return 0.0

    hits = sum(
        1
        for item_id in top_k
        if item_id in relevant_ids
    )

    return hits / len(top_k)


def reciprocal_rank(
    retrieved_ids: list[str],
    relevant_ids: set[str],
) -> float:
    """
    Reciprocal rank of the first relevant result.
    """

    if not relevant_ids:
        return 0.0

    for rank, item_id in enumerate(
        retrieved_ids,
        start=1,
    ):
        if item_id in relevant_ids:
            return 1.0 / rank

    return 0.0


def ndcg_at_k(
    retrieved_ids: list[str],
    relevant_ids: set[str],
    k: int,
) -> float:
    """
    Binary-relevance NDCG@K.
    """

    if k <= 0 or not relevant_ids:
        return 0.0

    top_k = retrieved_ids[:k]

    dcg = 0.0

    for rank, item_id in enumerate(
        top_k,
        start=1,
    ):
        if item_id in relevant_ids:
            dcg += 1.0 / math.log2(
                rank + 1,
            )

    ideal_hits = min(
        len(relevant_ids),
        k,
    )

    if ideal_hits == 0:
        return 0.0

    idcg = sum(
        1.0 / math.log2(rank + 1)
        for rank in range(
            1,
            ideal_hits + 1,
        )
    )

    return dcg / idcg