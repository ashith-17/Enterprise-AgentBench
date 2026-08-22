import json
from pathlib import Path

from app.evaluation.dataset import EvaluationDataset
from app.rag.engine import RAGEngine
from app.rag.schemas import RAGQuery


class RerankerDatasetBuilder:
    """
    Builds reranker training pairs from the benchmark.

    Only hard negatives that actually appear in the
    dense retrieval candidate pool are used for the
    primary reranker training dataset.
    """

    def __init__(
        self,
        rag_engine: RAGEngine | None = None,
    ):
        self.rag_engine = (
            rag_engine
            or RAGEngine()
        )

    def build(
        self,
        samples,
        *,
        retrieval_top_k: int = 10,
    ) -> list[dict]:
        """
        Build query/positive/negative training pairs.
        """

        records: list[dict] = []

        for sample in samples:

            if not sample.is_answerable:
                continue

            if not sample.relevant_chunk_ids:
                continue

            if not sample.hard_negative_chunk_ids:
                continue

            result = (
                self.rag_engine.retrieve_context(
                    RAGQuery(
                        query=sample.question,
                        top_k=retrieval_top_k,
                        rerank_top_k=retrieval_top_k,
                        project_id=sample.project_id,
                        organization_id=(
                            sample.organization_id
                        ),
                    )
                )
            )

            dense_ids = set(
                result.metadata.get(
                    "retrieved_ids",
                    [],
                )
            )

            candidate_text = {
                source.id: source.text
                for source in result.context.sources
            }

            # --------------------------------------
            # The current RAG context only contains
            # max_chunks sources, so use the full
            # dense retrieval result metadata plus
            # a direct corpus lookup below.
            # --------------------------------------

            corpus = self._load_corpus_texts()

            # --------------------------------------
            # Only use hard negatives that actually
            # reached dense top-k.
            # --------------------------------------

            usable_negatives = [
                negative_id
                for negative_id
                in sample.hard_negative_chunk_ids
                if negative_id in dense_ids
            ]

            if not usable_negatives:
                continue

            for positive_id in (
                sample.relevant_chunk_ids
            ):
                positive_text = corpus.get(
                    positive_id
                )

                if not positive_text:
                    continue

                for negative_id in (
                    usable_negatives
                ):
                    negative_text = corpus.get(
                        negative_id
                    )

                    if not negative_text:
                        continue

                    records.append(
                        {
                            "query": (
                                sample.question
                            ),

                            "positive": (
                                positive_text
                            ),

                            "negative": (
                                negative_text
                            ),

                            "sample_id": (
                                sample.id
                            ),

                            "category": (
                                sample.metadata.get(
                                    "category"
                                )
                            ),

                            "positive_id": (
                                positive_id
                            ),

                            "negative_id": (
                                negative_id
                            ),
                        }
                    )

        return records

    @staticmethod
    def _load_corpus_texts() -> dict[str, str]:
        """
        Load indexed corpus texts keyed by vector ID.
        """

        from app.evaluation.corpus import (
            EvaluationCorpus,
        )

        chunks = (
            EvaluationCorpus().list_chunks()
        )

        return {
            chunk["id"]: chunk["text"]
            for chunk in chunks
        }

    @staticmethod
    def save(
        records: list[dict],
        output_path: str | Path,
    ) -> Path:
        """
        Save reranker training pairs as JSONL.
        """

        output_path = Path(
            output_path
        )

        output_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        with output_path.open(
            "w",
            encoding="utf-8",
        ) as file:

            for record in records:
                file.write(
                    json.dumps(
                        record,
                        ensure_ascii=False,
                    )
                    + "\n"
                )

        return output_path