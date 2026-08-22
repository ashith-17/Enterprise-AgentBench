from dataclasses import dataclass


@dataclass(frozen=True)
class EmbeddingConfig:
    """
    Describes the embedding configuration used
    by the application.
    """

    provider: str

    model: str

    dimension: int