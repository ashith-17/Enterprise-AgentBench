import re


def normalize_text(
    text: str,
) -> str:
    """
    Normalize text for lexical comparison.
    """

    text = text.lower()

    text = re.sub(
        r"[^a-z0-9\s]",
        " ",
        text,
    )

    text = re.sub(
        r"\s+",
        " ",
        text,
    )

    return text.strip()


def token_set(
    text: str,
) -> set[str]:
    """
    Return normalized unique tokens.
    """

    normalized = normalize_text(
        text,
    )

    if not normalized:
        return set()

    return set(
        normalized.split()
    )


def answer_relevance(
    answer: str,
    reference_answer: str | None,
) -> float | None:
    """
    Lexical overlap between generated answer
    and reference answer.

    This is a transparent baseline metric,
    not a semantic judge.
    """

    if reference_answer is None:
        return None

    answer_tokens = token_set(
        answer,
    )

    reference_tokens = token_set(
        reference_answer,
    )

    if not reference_tokens:
        return None

    overlap = (
        answer_tokens
        & reference_tokens
    )

    return (
        len(overlap)
        / len(reference_tokens)
    )


def context_coverage(
    answer: str,
    context: str,
) -> float:
    """
    Fraction of answer tokens that also appear
    in the retrieved context.
    """

    answer_tokens = token_set(
        answer,
    )

    context_tokens = token_set(
        context,
    )

    if not answer_tokens:
        return 0.0

    if not context_tokens:
        return 0.0

    overlap = (
        answer_tokens
        & context_tokens
    )

    return (
        len(overlap)
        / len(answer_tokens)
    )


def citation_count(
    answer: str,
) -> int:
    """
    Count supported source citation styles.

    Supported:
        [Source 1]
        【Source 1】
    """

    matches = re.findall(
        r"(?:\[|【)Source\s+\d+(?:\]|】)",
        answer,
        flags=re.IGNORECASE,
    )

    return len(matches)


def citation_grounded(
    answer: str,
    source_count: int,
) -> bool:
    """
    Determine whether the answer contains at least
    one valid source citation when retrieved sources
    exist.

    Supports:
        [Source N]
        【Source N】
    """

    if source_count == 0:
        return True

    citations = re.findall(
        r"(?:\[|【)Source\s+(\d+)(?:\]|】)",
        answer,
        flags=re.IGNORECASE,
    )

    for citation in citations:
        source_number = int(citation)

        if (
            1
            <= source_number
            <= source_count
        ):
            return True

    return False
def abstention_detected(
    answer: str,
) -> bool:
    """
    Detect whether the model appears to abstain
    because it lacks sufficient evidence.

    This is a simple baseline heuristic. It is not
    a semantic judge.
    """

    normalized = normalize_text(
        answer,
    )

    abstention_phrases = [
        "i do not have enough information",
        "i don't have enough information",
        "i do not have sufficient information",
        "i don't have sufficient information",
        "there is not enough information",
        "there is insufficient information",
        "insufficient information",
        "not enough information",
        "cannot determine from the provided context",
        "cannot answer from the provided context",
        "cannot be determined from the provided context",
        "the provided context does not contain",
        "the provided context does not provide",
        "the retrieved context does not contain",
        "the retrieved context does not provide",
        "i cannot determine",
        "i cannot answer",
        "i'm unable to determine",
        "i am unable to determine",
    ]

    return any(
        phrase in normalized
        for phrase in abstention_phrases
    )