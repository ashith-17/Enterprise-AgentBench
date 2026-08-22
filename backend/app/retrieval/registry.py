from app.retrieval.base_retriever import BaseRetriever
from app.retrieval.dense_retriever import DenseRetriever


class RetrievalRegistry:
    """
    Registry for retrieval providers.
    """

    _retrievers: dict[
        str,
        type[BaseRetriever],
    ] = {}

    @classmethod
    def register(
        cls,
        name: str,
        retriever: type[BaseRetriever],
    ) -> None:
        cls._retrievers[name] = retriever

    @classmethod
    def get(
        cls,
        name: str,
    ) -> BaseRetriever:
        if name not in cls._retrievers:
            raise ValueError(
                f"Unknown retriever: {name}"
            )

        return cls._retrievers[name]()

    @classmethod
    def available(
        cls,
    ) -> list[str]:
        return list(
            cls._retrievers.keys()
        )


RetrievalRegistry.register(
    "dense",
    DenseRetriever,
)