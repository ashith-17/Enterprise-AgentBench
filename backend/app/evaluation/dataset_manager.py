import json
from pathlib import Path

from app.evaluation.dataset_validator import (
    EvaluationDatasetValidator,
)
from app.evaluation.schemas import EvaluationSample


class EvaluationDatasetManager:
    """
    Manages benchmark datasets and dataset splits.
    """

    def __init__(
        self,
        root: str | Path = "evaluation_data/datasets",
    ):
        self.root = Path(root)

    def save(
        self,
        samples: list[EvaluationSample],
        split: str,
    ) -> Path:
        """
        Validate and save samples to a JSONL split.
        """

        valid_splits = {
            "train",
            "validation",
            "test",
        }

        if split not in valid_splits:
            raise ValueError(
                f"Invalid split: {split}. "
                f"Expected one of {sorted(valid_splits)}."
            )

        # ------------------------------------------
        # Validate before writing
        # ------------------------------------------

        EvaluationDatasetValidator.validate(
            samples,
        )

        # ------------------------------------------
        # Output directory
        # ------------------------------------------

        output_dir = (
            self.root / "retrieval"
        )

        output_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        output_path = (
            output_dir / f"{split}.jsonl"
        )

        # ------------------------------------------
        # Write JSONL
        # ------------------------------------------

        with output_path.open(
            "w",
            encoding="utf-8",
        ) as file:

            for sample in samples:

                record = {
                    "id": sample.id,

                    "question": (
                        sample.question
                    ),

                    "relevant_document_ids": (
                        sorted(
                            sample.relevant_document_ids
                        )
                    ),

                    "relevant_chunk_ids": (
                        sorted(
                            sample.relevant_chunk_ids
                        )
                    ),

                    "hard_negative_chunk_ids": (
                        sorted(
                            sample.hard_negative_chunk_ids
                        )
                    ),

                    "reference_answer": (
                        sample.reference_answer
                    ),

                    "project_id": (
                        sample.project_id
                    ),

                    "organization_id": (
                        sample.organization_id
                    ),

                    "is_answerable": (
                        sample.is_answerable
                    ),

                    "metadata": (
                        sample.metadata
                    ),
                }

                file.write(
                    json.dumps(
                        record,
                        ensure_ascii=False,
                    )
                    + "\n"
                )

        return output_path

    def load(
        self,
        split: str,
    ) -> list[EvaluationSample]:
        """
        Load one dataset split.
        """

        valid_splits = {
            "train",
            "validation",
            "test",
        }

        if split not in valid_splits:
            raise ValueError(
                f"Invalid split: {split}."
            )

        path = (
            self.root
            / "retrieval"
            / f"{split}.jsonl"
        )

        if not path.exists():
            raise FileNotFoundError(
                f"Dataset split not found: {path}"
            )

        samples: list[
            EvaluationSample
        ] = []

        with path.open(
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
                    data = json.loads(
                        line
                    )

                except json.JSONDecodeError as exc:
                    raise ValueError(
                        f"Invalid JSON on line "
                        f"{line_number} in {path}."
                    ) from exc

                samples.append(
                    EvaluationSample(
                        id=data["id"],

                        question=data[
                            "question"
                        ],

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

                        hard_negative_chunk_ids=set(
                            data.get(
                                "hard_negative_chunk_ids",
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

                        is_answerable=data.get(
                            "is_answerable",
                            True,
                        ),

                        metadata=data.get(
                            "metadata",
                            {},
                        ),
                    )
                )

        return samples