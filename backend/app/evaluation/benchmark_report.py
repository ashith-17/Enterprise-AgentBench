import json
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

from app.evaluation.dataset import EvaluationDataset
from app.evaluation.runner import EvaluationRunner


class BenchmarkReportRunner:
    """
    Runs the complete evaluation benchmark and
    produces one consolidated JSON report.
    """

    def __init__(
        self,
        *,
        dataset_path: str,
        retrieval_k: int = 5,
        generation_top_k: int = 5,
        generation_rerank_top_k: int = 3,
        provider: str = "groq",
        model: str = "openai/gpt-oss-120b",
        temperature: float = 0.2,
    ):
        self.dataset_path = Path(
            dataset_path
        )

        self.retrieval_k = retrieval_k

        self.generation_top_k = (
            generation_top_k
        )

        self.generation_rerank_top_k = (
            generation_rerank_top_k
        )

        self.provider = provider

        self.model = model

        self.temperature = temperature

    def run(self) -> dict:
        """
        Run retrieval and generation evaluation
        and combine them into one benchmark report.
        """

        # ------------------------------------------
        # Load dataset
        # ------------------------------------------

        dataset = EvaluationDataset(
            self.dataset_path
        )

        samples = dataset.load()

        if not samples:
            raise ValueError(
                "Evaluation dataset is empty."
            )

        # ------------------------------------------
        # Evaluation runner
        # ------------------------------------------

        runner = EvaluationRunner()

        # ------------------------------------------
        # Retrieval benchmark
        # ------------------------------------------

        retrieval_report = (
            runner.evaluate_dataset(
                samples,
                dataset_name=(
                    "baseline-v1-retrieval"
                ),
                k=self.retrieval_k,
            )
        )

        # ------------------------------------------
        # Generation benchmark
        # ------------------------------------------

        generation_report = (
            runner.evaluate_generation_dataset(
                samples,
                provider=self.provider,
                model=self.model,
                temperature=self.temperature,
                top_k=(
                    self.generation_top_k
                ),
                rerank_top_k=(
                    self.generation_rerank_top_k
                ),
                dataset_name=(
                    "baseline-v1-generation"
                ),
            )
        )

        # ------------------------------------------
        # Combined report
        # ------------------------------------------

        return {
            "benchmark": {
                "name": "Enterprise-AgentBench",
                "version": "baseline-v1",
                "created_at": (
                    datetime.utcnow()
                    .isoformat()
                    + "Z"
                ),
            },

            "dataset": {
                "path": str(
                    self.dataset_path
                ),
                "sample_count": len(
                    samples
                ),
            },

            "configuration": {
                "provider": self.provider,
                "model": self.model,
                "temperature": (
                    self.temperature
                ),
                "retrieval_k": (
                    self.retrieval_k
                ),
                "generation_top_k": (
                    self.generation_top_k
                ),
                "generation_rerank_top_k": (
                    self.generation_rerank_top_k
                ),
            },

            "retrieval": {
                "sample_count": (
                    retrieval_report.sample_count
                ),
                "metrics": {
                    "mean_recall_at_k": (
                        retrieval_report.metadata.get(
                            "mean_recall_at_k",
                            0.0,
                        )
                    ),
                    "mean_precision_at_k": (
                        retrieval_report.metadata.get(
                            "mean_precision_at_k",
                            0.0,
                        )
                    ),
                    "mean_mrr": (
                        retrieval_report.metadata.get(
                            "mean_mrr",
                            0.0,
                        )
                    ),
                    "mean_ndcg_at_k": (
                        retrieval_report.metadata.get(
                            "mean_ndcg_at_k",
                            0.0,
                        )
                    ),
                    "hard_negative_accuracy": (
                        retrieval_report.metadata.get(
                            "hard_negative_accuracy",
                            0.0,
                        )
                    ),
                    "unanswerable_accuracy": (
                        retrieval_report.metadata.get(
                            "unanswerable_accuracy",
                            0.0,
                        )
                    ),
                    "mean_hard_negative_separation": (
                        retrieval_report.metadata.get(
                            "mean_hard_negative_separation",
                            0.0,
                        )
                    ),
                    "mean_answerable_score_margin": (
                        retrieval_report.metadata.get(
                            "mean_answerable_score_margin",
                            0.0,
                        )
                    ),
                    "mean_unanswerable_score_margin": (
                        retrieval_report.metadata.get(
                            "mean_unanswerable_score_margin",
                            0.0,
                        )
                    ),
                },
                "results": self._serialize_results(
                    retrieval_report.retrieval_results
                ),
            },

            "generation": {
                "sample_count": (
                    generation_report.sample_count
                ),
                "metrics": {
                    "mean_relevance": (
                        generation_report.metadata.get(
                            "mean_relevance",
                            0.0,
                        )
                    ),
                    "mean_context_coverage": (
                        generation_report.metadata.get(
                            "mean_context_coverage",
                            0.0,
                        )
                    ),
                    "mean_semantic_relevance": (
                        generation_report.metadata.get(
                            "mean_semantic_relevance",
                            0.0,
                        )
                    ),
                    "mean_faithfulness": (
                        generation_report.metadata.get(
                            "mean_faithfulness",
                            0.0,
                        )
                    ),
                    "mean_groundedness": (
                        generation_report.metadata.get(
                            "mean_groundedness",
                            0.0,
                        )
                    ),
                    "citation_grounded_accuracy": (
                        generation_report.metadata.get(
                            "citation_grounded_accuracy",
                            0.0,
                        )
                    ),
                    "abstention_accuracy": (
                        generation_report.metadata.get(
                            "abstention_accuracy",
                            0.0,
                        )
                    ),
                },
                "results": self._serialize_results(
                    generation_report.generation_results
                ),
            },
        }

    @staticmethod
    def _serialize_results(
        results: list,
    ) -> list[dict]:
        """
        Convert dataclass results into JSON-safe
        dictionaries.
        """

        serialized = []

        for result in results:
            data = asdict(result)

            for key, value in data.items():
                if isinstance(
                    value,
                    set,
                ):
                    data[key] = sorted(
                        value
                    )

            serialized.append(
                data
            )

        return serialized

    @staticmethod
    def save(
        report: dict,
        path: str | Path,
    ) -> None:
        """
        Save benchmark report as JSON.
        """

        output_path = Path(
            path
        )

        output_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        with output_path.open(
            "w",
            encoding="utf-8",
        ) as file:
            json.dump(
                report,
                file,
                indent=2,
                ensure_ascii=False,
            )