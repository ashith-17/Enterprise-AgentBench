from app.reranking.base_reranker import BaseReranker
from app.reranking.cross_encoder_reranker import (
    CrossEncoderReranker,
)
from app.reranking.finetuned_reranker import (
    FineTunedCrossEncoderReranker,
)

class RerankerRegistry:
    """
    Registry for reranking providers.
    """

    _rerankers: dict[
        str,
        type[BaseReranker],
    ] = {}

    @classmethod
    def register(
        cls,
        name: str,
        reranker: type[BaseReranker],
    ) -> None:
        cls._rerankers[name] = reranker

    @classmethod
    def get(
        cls,
        name: str,
    ) -> BaseReranker:
        if name not in cls._rerankers:
            raise ValueError(
                f"Unknown reranker: {name}"
            )

        return cls._rerankers[name]()

    @classmethod
    def available(
        cls,
    ) -> list[str]:
        return list(
            cls._rerankers.keys()
        )


RerankerRegistry.register(
    "cross_encoder",
    CrossEncoderReranker,
)
RerankerRegistry.register(
    "fine_tuned_cross_encoder",
    FineTunedCrossEncoderReranker,
)