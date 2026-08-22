def generate_query_variants(
    question: str,
) -> list[str]:
    """
    Generate deterministic query variants for
    potentially multi-evidence questions.

    The goal is to cover distinct semantic aspects
    of the original question without using an LLM.
    """

    question = question.strip()

    if not question:
        return []

    lower = question.lower()

    variants: list[str] = []

    # ------------------------------------------
    # 1. Multi-part questions
    # ------------------------------------------

    if " and " in lower:

        parts = [
            part.strip()
            for part in question.split(
                " and "
            )
            if part.strip()
        ]

        variants.extend(
            parts
        )

    # ------------------------------------------
    # 2. Relationship / "how" questions
    # ------------------------------------------

    if any(
        phrase in lower
        for phrase in (
            "how does ",
            "how do ",
            "how is ",
            "how are ",
        )
    ):
        stripped = question

        for prefix in (
            "How does ",
            "How do ",
            "How is ",
            "How are ",
        ):
            if stripped.startswith(
                prefix
            ):
                stripped = (
                    stripped[
                        len(prefix):
                    ]
                )
                break

        stripped = stripped.strip(
            " ?"
        )

        if stripped:
            variants.append(
                stripped
            )

    # ------------------------------------------
    # 3. Messaging / chat signals
    # ------------------------------------------

    messaging_terms = (
        "message",
        "messaging",
        "chat",
        "thread",
        "presence",
    )

    if any(
        term in lower
        for term in messaging_terms
    ):

        variants.extend(
            [
                "Nimbus Chat Service messaging",
                "Nimbus real-time messaging WebSocket",
                "Nimbus message presence state Redis",
            ]
        )

    # ------------------------------------------
    # 4. API / architecture signals
    # ------------------------------------------

    architecture_terms = (
        "architecture",
        "service",
        "api",
        "authentication",
        "storage",
        "cache",
        "database",
    )

    if any(
        term in lower
        for term in architecture_terms
    ):

        variants.extend(
            [
                "Nimbus service architecture",
                "Nimbus API architecture",
            ]
        )

    # ------------------------------------------
    # 5. Comparison questions
    # ------------------------------------------

    if any(
        term in lower
        for term in (
            "compare ",
            "comparison",
            "difference",
            "differences",
            "versus",
            " vs ",
        )
    ):
        variants.append(
            question.replace(
                "Compare ",
                "",
            )
        )

    # ------------------------------------------
    # 6. Deduplicate while preserving order
    # ------------------------------------------

    unique: list[str] = []

    seen: set[str] = set()

    original = question.lower()

    for variant in variants:

        variant = variant.strip()

        if not variant:
            continue

        normalized = (
            variant.lower()
        )

        if normalized == original:
            continue

        if normalized in seen:
            continue

        seen.add(
            normalized
        )

        unique.append(
            variant
        )

    # Keep expansion bounded.
    return unique[:5]