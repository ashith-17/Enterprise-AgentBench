from dataclasses import dataclass, field


@dataclass
class ContextSource:
    """
    Represents one source used to build
    the final retrieval context.
    """

    id: str

    text: str

    score: float

    metadata: dict = field(
        default_factory=dict,
    )


@dataclass
class RetrievedContext:
    """
    Represents the final context passed
    toward the generation layer.
    """

    text: str

    sources: list[ContextSource] = field(
        default_factory=list,
    )

    metadata: dict = field(
        default_factory=dict,
    )