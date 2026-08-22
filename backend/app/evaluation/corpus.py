from app.vector_store.engine import VectorEngine


class EvaluationCorpus:
    """
    Provides access to indexed chunks for benchmark creation.
    """

    def __init__(
        self,
        vector_engine: VectorEngine | None = None,
    ):
        self.vector_engine = (
            vector_engine
            or VectorEngine()
        )

    def count(self) -> int:
        """
        Return the number of indexed chunks.
        """

        return self.vector_engine.count()

    def list_chunks(
        self,
    ) -> list[dict]:
        """
        Return indexed chunks for benchmark curation.
        """

        records = self.vector_engine.list()

        return [
            {
                "id": record.id,
                "text": record.text,
                "metadata": record.metadata,
            }
            for record in records
        ]