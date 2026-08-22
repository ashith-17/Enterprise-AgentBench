import json
from pathlib import Path

from app.evaluation.corpus import EvaluationCorpus
from app.evaluation.dataset_validator import (
    EvaluationDatasetValidator,
)


class BenchmarkV2Builder:
    """
    Builds the first real Benchmark v2 dataset from the
    current indexed corpus.

    Chunks are referenced by document_id + chunk_index,
    then resolved to their actual vector IDs.
    """

    def __init__(
        self,
    ):
        self.corpus = EvaluationCorpus()

        self.chunks = (
            self.corpus.list_chunks()
        )

        self.lookup = {
            (
                chunk["metadata"].get(
                    "document_id"
                ),
                chunk["metadata"].get(
                    "chunk_index"
                ),
            ): chunk["id"]
            for chunk in self.chunks
        }

        self.project_lookup = {
            (
                chunk["metadata"].get(
                    "document_id"
                ),
                chunk["metadata"].get(
                    "chunk_index"
                ),
            ): (
                chunk["metadata"].get(
                    "project_id"
                ),
                chunk["metadata"].get(
                    "organization_id"
                ),
            )
            for chunk in self.chunks
        }

    def chunk_id(
        self,
        document_id: int,
        chunk_index: int,
    ) -> str:
        """
        Resolve a document/chunk pair to its vector ID.
        """

        key = (
            document_id,
            chunk_index,
        )

        if key not in self.lookup:
            raise ValueError(
                f"Chunk not found: "
                f"document={document_id}, "
                f"chunk={chunk_index}"
            )

        return self.lookup[key]

    def scope(
        self,
        document_id: int,
        chunk_index: int = 0,
    ) -> tuple[int, int]:
        """
        Return project and organization IDs for
        a corpus chunk.
        """

        key = (
            document_id,
            chunk_index,
        )

        if key not in self.project_lookup:
            raise ValueError(
                f"Chunk not found: {key}"
            )

        return self.project_lookup[key]

    def sample(
        self,
        *,
        sample_id: str,
        question: str,
        relevant: list[tuple[int, int]],
        hard_negatives: list[tuple[int, int]],
        reference_answer: str | None,
        answerable: bool = True,
        scope_from: tuple[int, int] | None = None,
        category: str = "unknown",
    ) -> dict:
        """
        Build one benchmark sample.
        """

        if (
            scope_from is None
            and not relevant
        ):
            raise ValueError(
                f"{sample_id}: scope_from is required "
                "for samples without relevant chunks."
            )

        if scope_from is None:
            scope_from = relevant[0]

        document_id, chunk_index = (
            scope_from
        )

        project_id, organization_id = (
            self.scope(
                document_id,
                chunk_index,
            )
        )

        relevant_ids = [
            self.chunk_id(
                doc_id,
                chunk_idx,
            )
            for doc_id, chunk_idx
            in relevant
        ]

        hard_negative_ids = [
            self.chunk_id(
                doc_id,
                chunk_idx,
            )
            for doc_id, chunk_idx
            in hard_negatives
        ]

        return {
            "id": sample_id,

            "question": question,

            "relevant_document_ids": [],

            "relevant_chunk_ids": (
                relevant_ids
            ),

            "hard_negative_chunk_ids": (
                hard_negative_ids
            ),

            "reference_answer": (
                reference_answer
            ),

            "project_id": project_id,

            "organization_id": (
                organization_id
            ),

            "is_answerable": answerable,

            "metadata": {
                "category": category,
            },
        }

    def build(self) -> list[dict]:
        """
        Build 30 benchmark samples.
        """

        samples = []

        # ==================================================
        # 1. DIRECT FACTUAL — 10
        # ==================================================

        samples.append(
            self.sample(
                sample_id="q001",
                question=(
                    "When was Nimbus Labs founded?"
                ),
                relevant=[(7, 0)],
                hard_negatives=[(8, 0)],
                reference_answer=(
                    "Nimbus Labs was founded in 2019."
                ),
                category="direct",
            )
        )

        samples.append(
            self.sample(
                sample_id="q002",
                question=(
                    "How many organizations use Nimbus?"
                ),
                relevant=[(7, 0)],
                hard_negatives=[(9, 0)],
                reference_answer=(
                    "Nimbus is used by over 42,000 organizations."
                ),
                category="direct",
            )
        )

        samples.append(
            self.sample(
                sample_id="q003",
                question=(
                    "What are the five core product pillars "
                    "of Nimbus?"
                ),
                relevant=[(7, 1)],
                hard_negatives=[(10, 0)],
                reference_answer=(
                    "The five core product pillars are Boards, "
                    "Threads, Docs, Flows, and Insights."
                ),
                category="direct",
            )
        )

        samples.append(
            self.sample(
                sample_id="q004",
                question=(
                    "Which API gateway does Nimbus use?"
                ),
                relevant=[(8, 0)],
                hard_negatives=[(9, 0)],
                reference_answer=(
                    "Nimbus uses Kong as its API gateway."
                ),
                category="direct",
            )
        )

        samples.append(
            self.sample(
                sample_id="q005",
                question=(
                    "Which message broker is used as "
                    "Nimbus's event bus?"
                ),
                relevant=[(8, 0), (8, 2)],
                hard_negatives=[(10, 0)],
                reference_answer=(
                    "Nimbus uses Kafka as its event bus."
                ),
                category="direct",
            )
        )

        samples.append(
            self.sample(
                sample_id="q006",
                question=(
                    "What authentication protocols does "
                    "the Nimbus Auth Service support?"
                ),
                relevant=[(8, 1)],
                hard_negatives=[(9, 0)],
                reference_answer=(
                    "The Auth Service supports OAuth2/OIDC "
                    "and SAML for enterprise SSO."
                ),
                category="direct",
            )
        )

        samples.append(
            self.sample(
                sample_id="q007",
                question=(
                    "What encryption standard is used for "
                    "Nimbus customer data at rest?"
                ),
                relevant=[(10, 0)],
                hard_negatives=[(8, 2)],
                reference_answer=(
                    "Customer data in PostgreSQL and object "
                    "storage is encrypted using AES-256."
                ),
                category="direct",
            )
        )

        samples.append(
            self.sample(
                sample_id="q008",
                question=(
                    "How long are deleted tasks, documents, "
                    "and messages recoverable?"
                ),
                relevant=[(10, 1)],
                hard_negatives=[(12, 3)],
                reference_answer=(
                    "Deleted tasks, documents, and messages "
                    "are retained in a recoverable state for 30 days."
                ),
                category="direct",
            )
        )

        samples.append(
            self.sample(
                sample_id="q009",
                question=(
                    "How can a user create a new board in Nimbus?"
                ),
                relevant=[(11, 0)],
                hard_negatives=[(7, 1)],
                reference_answer=(
                    "Click '+ New Board' in the left sidebar, "
                    "choose a template or start from scratch, "
                    "add workflow columns, and add a task."
                ),
                category="direct",
            )
        )

        samples.append(
            self.sample(
                sample_id="q010",
                question=(
                    "What should a user do if a board is not "
                    "updating in real time?"
                ),
                relevant=[(12, 1)],
                hard_negatives=[(11, 1)],
                reference_answer=(
                    "Check WebSocket connectivity, including whether "
                    "a firewall or VPN blocks port 443; Nimbus falls "
                    "back to polling, which may delay updates."
                ),
                category="direct",
            )
        )

        # ==================================================
        # 2. PARAPHRASED / SEMANTIC — 5
        # ==================================================

        samples.append(
            self.sample(
                sample_id="q011",
                question=(
                    "What problem is Nimbus designed to solve "
                    "for distributed teams?"
                ),
                relevant=[(7, 0)],
                hard_negatives=[(11, 0)],
                reference_answer=(
                    "Nimbus aims to reduce the friction between "
                    "planning work and doing work for distributed teams."
                ),
                category="paraphrase",
            )
        )

        samples.append(
            self.sample(
                sample_id="q012",
                question=(
                    "Why does Nimbus keep each cloud region isolated?"
                ),
                relevant=[(8, 0)],
                hard_negatives=[(10, 0)],
                reference_answer=(
                    "Each region has an isolated stack to support "
                    "latency and data-residency requirements."
                ),
                category="paraphrase",
            )
        )

        samples.append(
            self.sample(
                sample_id="q013",
                question=(
                    "What does Redis handle in the Nimbus architecture?"
                ),
                relevant=[(8, 2)],
                hard_negatives=[(8, 1)],
                reference_answer=(
                    "Redis is used for caching, session/presence data, "
                    "and rate-limit counters; its contents are not treated as durable."
                ),
                category="paraphrase",
            )
        )

        samples.append(
            self.sample(
                sample_id="q014",
                question=(
                    "Which roles are available by default in Nimbus "
                    "role-based access control?"
                ),
                relevant=[(10, 0)],
                hard_negatives=[(7, 1)],
                reference_answer=(
                    "The default RBAC roles are Viewer, Member, Admin, and Owner."
                ),
                category="paraphrase",
            )
        )

        samples.append(
            self.sample(
                sample_id="q015",
                question=(
                    "How does Nimbus deal with real-time chat "
                    "connectivity failures?"
                ),
                relevant=[(8, 1), (12, 1)],
                hard_negatives=[(11, 1)],
                reference_answer=(
                    "Nimbus uses WebSockets for real-time messaging and "
                    "falls back to long-polling; the user guide also notes "
                    "that the platform falls back to polling when WebSocket "
                    "connectivity is blocked."
                ),
                category="paraphrase",
            )
        )

        # ==================================================
        # 3. HARD-NEGATIVE — 5
        # ==================================================

        samples.append(
            self.sample(
                sample_id="q016",
                question=(
                    "What is Nimbus's Enterprise plan price?"
                ),
                relevant=[(7, 2)],
                hard_negatives=[(10, 2)],
                reference_answer=(
                    "The Enterprise plan has custom pricing."
                ),
                category="hard_negative",
            )
        )

        samples.append(
            self.sample(
                sample_id="q017",
                question=(
                    "What is the target uptime for the Nimbus platform?"
                ),
                relevant=[(8, 2)],
                hard_negatives=[(10, 2)],
                reference_answer=(
                    "The platform targets 99.95% uptime."
                ),
                category="hard_negative",
            )
        )

        samples.append(
            self.sample(
                sample_id="q018",
                question=(
                    "Which API version is documented by Nimbus?"
                ),
                relevant=[(9, 0)],
                hard_negatives=[(8, 0)],
                reference_answer=(
                    "The documentation is for Nimbus API v2."
                ),
                category="hard_negative",
            )
        )

        samples.append(
            self.sample(
                sample_id="q019",
                question=(
                    "Which Nimbus plan supports enforced MFA?"
                ),
                relevant=[(10, 0)],
                hard_negatives=[(7, 2)],
                reference_answer=(
                    "Enterprise plans support enforced MFA."
                ),
                category="hard_negative",
            )
        )

        samples.append(
            self.sample(
                sample_id="q020",
                question=(
                    "How long does Nimbus retain deleted tasks "
                    "before permanent purging?"
                ),
                relevant=[(10, 1)],
                hard_negatives=[(12, 3)],
                reference_answer=(
                    "Deleted tasks are recoverable for 30 days "
                    "and are permanently purged after that."
                ),
                category="hard_negative",
            )
        )

        # ==================================================
        # 4. MULTI-CHUNK — 4
        # ==================================================

        samples.append(
            self.sample(
                sample_id="q021",
                question=(
                    "What technologies are used for Nimbus "
                    "persistent storage and caching?"
                ),
                relevant=[(8, 0), (8, 2)],
                hard_negatives=[(9, 0)],
                reference_answer=(
                    "Nimbus uses PostgreSQL as the system of record "
                    "and Redis for caching, session/presence data, "
                    "and rate-limit counters."
                ),
                category="multi_chunk",
            )
        )

        samples.append(
            self.sample(
                sample_id="q022",
                question=(
                    "What happens when a Nimbus user sends a message "
                    "and how is message presence handled?"
                ),
                relevant=[(8, 1), (11, 1)],
                hard_negatives=[(12, 1)],
                reference_answer=(
                    "Nimbus uses WebSockets for real-time messaging, "
                    "stores message history in PostgreSQL, and keeps "
                    "presence state in Redis."
                ),
                category="multi_chunk",
            )
        )

        samples.append(
            self.sample(
                sample_id="q023",
                question=(
                    "What are the Nimbus data-residency controls "
                    "and what information may cross regions?"
                ),
                relevant=[(8, 0), (10, 0)],
                hard_negatives=[(8, 2)],
                reference_answer=(
                    "Nimbus runs isolated regional stacks. Customer "
                    "content stays in its region, while limited billing "
                    "and account-recovery metadata may cross regions. "
                    "Enterprise customers can pin a workspace to a region."
                ),
                category="multi_chunk",
            )
        )

        samples.append(
            self.sample(
                sample_id="q024",
                question=(
                    "What happens to a deleted Nimbus item after the "
                    "30-day recovery window?"
                ),
                relevant=[(10, 1), (12, 3)],
                hard_negatives=[(11, 2)],
                reference_answer=(
                    "After 30 days, deleted items are permanently purged "
                    "and cannot be recovered."
                ),
                category="multi_chunk",
            )
        )

        # ==================================================
        # 5. UNANSWERABLE — 3
        # ==================================================

        samples.append(
            self.sample(
                sample_id="q025",
                question=(
                    "What programming language was used to implement "
                    "the Nimbus backend services?"
                ),
                relevant=[],
                hard_negatives=[(8, 1), (9, 0)],
                reference_answer=None,
                answerable=False,
                scope_from=(8, 0),
                category="unanswerable",
            )
        )

        samples.append(
            self.sample(
                sample_id="q026",
                question=(
                    "What machine learning model does Nimbus use "
                    "for task prioritization?"
                ),
                relevant=[],
                hard_negatives=[(8, 2), (11, 0)],
                reference_answer=None,
                answerable=False,
                scope_from=(7, 0),
                category="unanswerable",
            )
        )

        samples.append(
            self.sample(
                sample_id="q027",
                question=(
                    "What is Nimbus's exact annual revenue?"
                ),
                relevant=[],
                hard_negatives=[(7, 0), (10, 0)],
                reference_answer=None,
                answerable=False,
                scope_from=(7, 0),
                category="unanswerable",
            )
        )

        # ==================================================
        # 6. CROSS-DOCUMENT / COMPARISON — 3
        # ==================================================

        samples.append(
            self.sample(
                sample_id="q028",
                question=(
                    "How do the Nimbus API authentication model "
                    "and the Auth Service authentication mechanisms "
                    "relate to each other?"
                ),
                relevant=[(9, 0), (8, 1)],
                hard_negatives=[(11, 1)],
                reference_answer=(
                    "The public API requires a Bearer token, while the "
                    "Auth Service handles OAuth2/OIDC, SAML enterprise "
                    "SSO, sessions, and JWT issuance."
                ),
                category="cross_document",
            )
        )

        samples.append(
            self.sample(
                sample_id="q029",
                question=(
                    "Compare Nimbus's documented API rate limits with "
                    "its general platform reliability target."
                ),
                relevant=[(9, 0), (8, 2)],
                hard_negatives=[(10, 2)],
                reference_answer=(
                    "The API rate limits are 300 requests/minute for Team, "
                    "900 for Business, and 3,000 negotiable for Enterprise, "
                    "while the platform targets 99.95% uptime."
                ),
                category="cross_document",
            )
        )

        samples.append(
            self.sample(
                sample_id="q030",
                question=(
                    "How do Nimbus's user-guide recovery instructions "
                    "compare with the security policy's retention rule?"
                ),
                relevant=[(12, 3), (10, 1)],
                hard_negatives=[(11, 0)],
                reference_answer=(
                    "The user guide says deleted items can be restored "
                    "within 30 days from Trash, while the security policy "
                    "states that deleted tasks, documents, and messages "
                    "are recoverable for 30 days and then permanently purged."
                ),
                category="cross_document",
            )
        )

        return samples

    def save(
        self,
        output_path: str | Path,
    ) -> Path:
        """
        Build, validate, and save Benchmark v2.
        """

        samples = self.build()

        # ------------------------------------------
        # Validate generated benchmark
        # ------------------------------------------

        from app.evaluation.schemas import (
            EvaluationSample,
        )

        parsed_samples = [
            EvaluationSample(
                id=sample["id"],
                question=sample["question"],
                relevant_document_ids=set(
                    sample[
                        "relevant_document_ids"
                    ]
                ),
                relevant_chunk_ids=set(
                    sample[
                        "relevant_chunk_ids"
                    ]
                ),
                hard_negative_chunk_ids=set(
                    sample[
                        "hard_negative_chunk_ids"
                    ]
                ),
                reference_answer=(
                    sample[
                        "reference_answer"
                    ]
                ),
                project_id=sample[
                    "project_id"
                ],
                organization_id=sample[
                    "organization_id"
                ],
                is_answerable=sample[
                    "is_answerable"
                ],
                metadata=sample[
                    "metadata"
                ],
            )
            for sample in samples
        ]

        EvaluationDatasetValidator.validate(
            parsed_samples
        )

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

            for sample in samples:
                file.write(
                    json.dumps(
                        sample,
                        ensure_ascii=False,
                    )
                    + "\n"
                )

        return output_path