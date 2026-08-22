from dataclasses import dataclass, field


@dataclass
class Embedding:
    """
    Represents a generated embedding.
    """

    vector: list[float]

    dimension: int

    model: str

    provider: str

    metadata: dict = field(
        default_factory=dict,
    )