from sentence_transformers import SentenceTransformer

from app.embeddings.base_provider import (
    BaseEmbeddingProvider,
)
from app.embeddings.schemas import (
    Embedding,
)


class HuggingFaceEmbeddingProvider(
    BaseEmbeddingProvider,
):
    """
    HuggingFace SentenceTransformer provider.
    """

    DEFAULT_MODEL = (
        "BAAI/bge-small-en-v1.5"
    )

    def __init__(
        self,
        model_name: str | None = None,
    ):
        self._model_name = (
            model_name
            or self.DEFAULT_MODEL
        )

        self.model = SentenceTransformer(
            self._model_name,
        )

    def embed(
        self,
        text: str,
    ) -> Embedding:

        vector = (
            self.model.encode(
                text,
                normalize_embeddings=True,
            )
            .tolist()
        )

        return Embedding(
            vector=vector,
            dimension=len(vector),
            model=self._model_name,
            provider="huggingface",
        )

    def embed_batch(
        self,
        texts: list[str],
    ) -> list[Embedding]:

        vectors = self.model.encode(
            texts,
            normalize_embeddings=True,
        )

        return [
            Embedding(
                vector=vector.tolist(),
                dimension=len(vector),
                model=self._model_name,
                provider="huggingface",
            )
            for vector in vectors
        ]

    def dimension(
        self,
    ) -> int:

        return (
            self.model
            .get_sentence_embedding_dimension()
        )

    def model_name(
        self,
    ) -> str:

        return self._model_name