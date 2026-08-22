from app.vector_store.base_store import (
    BaseVectorStore,
)
from app.vector_store.chroma_store import (
    ChromaVectorStore,
)


class VectorStoreRegistry:
    """
    Registry of vector store providers.
    """

    _stores: dict[
        str,
        type[BaseVectorStore],
    ] = {}

    @classmethod
    def register(
        cls,
        name: str,
        store: type[BaseVectorStore],
    ) -> None:
        cls._stores[name] = store

    @classmethod
    def get(
        cls,
        name: str,
    ) -> BaseVectorStore:

        if name not in cls._stores:
            raise ValueError(
                f"Unknown vector store: {name}"
            )

        return cls._stores[name]()

    @classmethod
    def available(
        cls,
    ) -> list[str]:

        return list(
            cls._stores.keys()
        )


VectorStoreRegistry.register(
    "chroma",
    ChromaVectorStore,
)