from dataclasses import dataclass, field


@dataclass
class Chunk:
    """
    Represents a single chunk of a document.
    """

    text: str

    index: int

    metadata: dict = field(
        default_factory=dict,
    )