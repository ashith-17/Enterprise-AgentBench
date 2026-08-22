import json
from pathlib import Path

from app.vector_store.engine import VectorEngine


class BenchmarkCurator:
    """
    Helps create benchmark annotation templates from the
    currently indexed vector corpus.
    """

    def __init__(
        self,
        vector_engine: VectorEngine | None = None,
    ):
        self.vector_engine = (
            vector_engine
            or VectorEngine()
        )

    def corpus(self) -> list[dict]:
        """
        Return the indexed corpus in a simple,
        annotation-friendly format.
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

    def same_project_other_document_chunks(
        self,
        *,
        project_id: int | None,
        organization_id: int | None,
        document_id: int | None,
    ) -> list[dict]:
        """
        Return chunks from the same project and organization,
        excluding every chunk belonging to the source document.
        """

        chunks = []

        for chunk in self.corpus():
            metadata = chunk["metadata"]

            # ------------------------------------------
            # Project filter
            # ------------------------------------------

            if (
                project_id is not None
                and metadata.get("project_id")
                != project_id
            ):
                continue

            # ------------------------------------------
            # Organization filter
            # ------------------------------------------

            if (
                organization_id is not None
                and metadata.get(
                    "organization_id"
                )
                != organization_id
            ):
                continue

            # ------------------------------------------
            # Exclude source document
            # ------------------------------------------

            if (
                document_id is not None
                and metadata.get("document_id")
                == document_id
            ):
                continue

            chunks.append(chunk)

        return chunks

    def create_template(
        self,
        output_path: str | Path,
    ) -> Path:
        """
        Create an empty JSONL benchmark annotation
        template from the indexed corpus.

        Each template record contains the source chunk
        and candidate hard negatives from other documents
        in the same project and organization.
        """

        output_path = Path(
            output_path
        )

        output_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        corpus = self.corpus()

        with output_path.open(
            "w",
            encoding="utf-8",
        ) as file:

            for index, chunk in enumerate(
                corpus,
                start=1,
            ):
                metadata = chunk[
                    "metadata"
                ]

                project_id = metadata.get(
                    "project_id"
                )

                organization_id = metadata.get(
                    "organization_id"
                )

                document_id = metadata.get(
                    "document_id"
                )

                # --------------------------------------
                # Same-project / different-document
                # candidates
                # --------------------------------------

                candidates = (
                    self.same_project_other_document_chunks(
                        project_id=project_id,
                        organization_id=(
                            organization_id
                        ),
                        document_id=document_id,
                    )
                )

                record = {
                    "id": f"q{index:04d}",

                    "question": "",

                    "relevant_document_ids": [],

                    "relevant_chunk_ids": [],

                    "hard_negative_chunk_ids": [],

                    "reference_answer": None,

                    "project_id": project_id,

                    "organization_id": (
                        organization_id
                    ),

                    "is_answerable": True,

                    "metadata": {
                        "source_chunk_id": (
                            chunk["id"]
                        ),

                        "source_document_id": (
                            document_id
                        ),

                        "chunk_text": (
                            chunk["text"]
                        ),

                        "same_project_other_document_candidates": [
                            {
                                "id": candidate[
                                    "id"
                                ],
                                "document_id": candidate[
                                    "metadata"
                                ].get(
                                    "document_id"
                                ),
                                "text": candidate[
                                    "text"
                                ],
                            }
                            for candidate in candidates
                        ],
                    },
                }

                file.write(
                    json.dumps(
                        record,
                        ensure_ascii=False,
                    )
                    + "\n"
                )

        return output_path