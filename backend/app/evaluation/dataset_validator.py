from collections import Counter

from app.evaluation.schemas import (
    EvaluationSample,
)


class DatasetValidationError(
    ValueError,
):
    """
    Raised when an evaluation dataset
    contains invalid samples.
    """


class EvaluationDatasetValidator:
    """
    Validates evaluation benchmark samples.
    """

    @staticmethod
    def validate(
        samples: list[EvaluationSample],
    ) -> None:
        """
        Validate the complete dataset.

        Raises:
            DatasetValidationError:
                If the dataset is invalid.
        """

        if not samples:
            raise DatasetValidationError(
                "Dataset is empty."
            )

        # ------------------------------------------
        # Sample IDs
        # ------------------------------------------

        ids = [
            sample.id
            for sample in samples
        ]

        duplicate_ids = [
            sample_id
            for sample_id, count in (
                Counter(ids).items()
            )
            if count > 1
        ]

        if duplicate_ids:
            raise DatasetValidationError(
                "Duplicate sample IDs: "
                f"{duplicate_ids}"
            )

        # ------------------------------------------
        # Validate each sample
        # ------------------------------------------

        normalized_questions: dict[
            str,
            str,
        ] = {}

        for sample in samples:
            sample_id = sample.id

            # --------------------------------------
            # Question
            # --------------------------------------

            if not sample.question.strip():
                raise DatasetValidationError(
                    f"{sample_id}: question is empty."
                )

            normalized_question = (
                " ".join(
                    sample.question
                    .lower()
                    .split()
                )
            )

            existing_id = (
                normalized_questions.get(
                    normalized_question
                )
            )

            if existing_id is not None:
                raise DatasetValidationError(
                    f"{sample_id}: duplicate "
                    f"question with {existing_id}."
                )

            normalized_questions[
                normalized_question
            ] = sample_id

            # --------------------------------------
            # Answerable samples
            # --------------------------------------

            if sample.is_answerable:
                if not (
                    sample.relevant_chunk_ids
                    or sample.relevant_document_ids
                ):
                    raise DatasetValidationError(
                        f"{sample_id}: answerable "
                        "sample has no relevant "
                        "document or chunk."
                    )

            # --------------------------------------
            # Unanswerable samples
            # --------------------------------------

            else:
                if (
                    sample.relevant_chunk_ids
                    or sample.relevant_document_ids
                ):
                    raise DatasetValidationError(
                        f"{sample_id}: unanswerable "
                        "sample cannot have relevant "
                        "documents or chunks."
                    )

            # --------------------------------------
            # Hard negatives
            # --------------------------------------

            overlap = (
                sample.relevant_chunk_ids
                & sample.hard_negative_chunk_ids
            )

            if overlap:
                raise DatasetValidationError(
                    f"{sample_id}: chunks appear "
                    "as both relevant and hard "
                    f"negative: {sorted(overlap)}"
                )

            # --------------------------------------
            # Empty hard-negative IDs
            # --------------------------------------

            for chunk_id in (
                sample.hard_negative_chunk_ids
            ):
                if not chunk_id.strip():
                    raise DatasetValidationError(
                        f"{sample_id}: empty "
                        "hard-negative chunk ID."
                    )

            # --------------------------------------
            # Project / organization consistency
            # --------------------------------------

            if (
                sample.project_id is not None
                and sample.project_id <= 0
            ):
                raise DatasetValidationError(
                    f"{sample_id}: invalid "
                    f"project_id={sample.project_id}."
                )

            if (
                sample.organization_id is not None
                and sample.organization_id <= 0
            ):
                raise DatasetValidationError(
                    f"{sample_id}: invalid "
                    "organization_id="
                    f"{sample.organization_id}."
                )