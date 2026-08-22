import json
from pathlib import Path

from app.evaluation.schemas import EvaluationSample


class EvaluationDataset:
    """
    Loads evaluation samples from JSONL.
    """

    def __init__(
        self,
        path: str | Path,
    ):
        self.path = Path(path)

    def load(self) -> list[EvaluationSample]:
        """
        Load all evaluation samples.
        """

        if not self.path.exists():
            raise FileNotFoundError(
                f"Evaluation dataset not found: {self.path}"
            )

        samples: list[EvaluationSample] = []

        with self.path.open(
            "r",
            encoding="utf-8-sig",
        ) as file:
            for line_number, line in enumerate(
                file,
                start=1,
            ):
                line = line.strip()

                if not line:
                    continue

                try:
                    data = json.loads(line)
                except json.JSONDecodeError as exc:
                    raise ValueError(
                        f"Invalid JSON on line {line_number}."
                    ) from exc

                samples.append(
                    EvaluationSample(
                        id=data["id"],
                        question=data["question"],
                        relevant_document_ids=set(
                            data.get(
                                "relevant_document_ids",
                                [],
                            )
                        ),
                        relevant_chunk_ids=set(
                            data.get(
                                "relevant_chunk_ids",
                                [],
                            )
                        ),
                        reference_answer=data.get(
                            "reference_answer"
                        ),
                        project_id=data.get(
                            "project_id"
                        ),
                        organization_id=data.get(
                            "organization_id"
                        ),
                        metadata=data.get(
                            "metadata",
                            {},
                        ),

                        is_answerable=data.get(
                           "is_answerable",
                           True,
                        ),
                        
                        hard_negative_chunk_ids=set(
                            data.get(
                                "hard_negative_chunk_ids",
                                [],
                            )
                        ),
                    )
                )

        return samples