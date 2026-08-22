import json
import time
from pathlib import Path

from app.evaluation.dataset import EvaluationDataset
from app.rag.generation_engine import RAGGenerationEngine
from app.rag.schemas import RAGQuery
from app.retrieval.query_variants import (
    generate_query_variants,
)


DATASET_PATH = (
    "evaluation_data/retrieval/benchmark_v2.jsonl"
)

OUTPUT_PATH = Path(
    "evaluation_data/generation/final_results.jsonl"
)

PROVIDER = "groq"
MODEL = "openai/gpt-oss-120b"
TEMPERATURE = 0.2


OUTPUT_PATH.parent.mkdir(
    parents=True,
    exist_ok=True,
)


# ------------------------------------------
# Load existing completed results
# ------------------------------------------

completed = {}

if OUTPUT_PATH.exists():

    for line in OUTPUT_PATH.read_text(
        encoding="utf-8"
    ).splitlines():

        if not line.strip():
            continue

        try:
            row = json.loads(line)

            sample_id = row.get(
                "sample_id"
            )

            if sample_id:
                completed[sample_id] = row

        except json.JSONDecodeError:
            continue


samples = EvaluationDataset(
    DATASET_PATH
).load()

engine = RAGGenerationEngine()


print(
    "Total samples:",
    len(samples),
)

print(
    "Already completed:",
    len(completed),
)

print()


# ------------------------------------------
# Open output in append mode
# ------------------------------------------

with OUTPUT_PATH.open(
    "a",
    encoding="utf-8",
) as output_file:

    for sample in samples:

        if sample.id in completed:
            print(
                "SKIP",
                sample.id,
                "(already completed)",
            )
            continue

        print()
        print(
            "=" * 70
        )
        print(
            "Running:",
            sample.id,
            sample.metadata.get(
                "category"
            ),
        )

        variants = (
            generate_query_variants(
                sample.question
            )
        )

        try:

            start = time.perf_counter()

            response, result = (
                engine.generate(
                    request=RAGQuery(
                        query=sample.question,
                        top_k=10,
                        rerank_top_k=10,
                        project_id=(
                            sample.project_id
                        ),
                        organization_id=(
                            sample.organization_id
                        ),
                        query_variants=variants,
                        use_multi_query=False,
                        per_query_top_k=5,
                    ),
                    provider=PROVIDER,
                    model=MODEL,
                    temperature=TEMPERATURE,
                )
            )

            elapsed = (
                time.perf_counter()
                - start
            )

            evidence = result.metadata.get(
                "evidence_sufficiency",
                {},
            )

            abstention = result.metadata.get(
                "abstention",
                {},
            )

            evidence_check = result.metadata.get(
                "evidence_check",
                {},
            )

            row = {
                "sample_id": sample.id,
                "category": sample.metadata.get(
                    "category"
                ),
                "is_answerable": (
                    sample.is_answerable
                ),
                "question": sample.question,
                "answer": response.content,
                "abstained": (
                    abstention.get(
                        "abstained",
                        False,
                    )
                ),
                "abstention_reason": (
                    abstention.get(
                        "reason"
                    )
                ),
                "evidence_checked": (
                    evidence_check.get(
                        "checked",
                        False,
                    )
                ),
                "evidence_sufficient": (
                    evidence.get(
                        "sufficient"
                    )
                ),
                "evidence_confidence": (
                    evidence.get(
                        "confidence"
                    )
                ),
                "evidence_explanation": (
                    evidence.get(
                        "explanation"
                    )
                ),
                "retrieval_confidence": (
                    result.metadata.get(
                        "confidence"
                    )
                ),
                "multi_query": (
                    result.metadata.get(
                        "multi_query"
                    )
                ),
                "reranked_ids": (
                    result.metadata.get(
                        "reranked_ids",
                        [],
                    )
                ),
                "elapsed_seconds": elapsed,
            }

            output_file.write(
                json.dumps(
                    row,
                    ensure_ascii=False,
                )
                + "\n"
            )

            output_file.flush()

            completed[sample.id] = row

            print(
                "Completed:",
                sample.id,
            )

            print(
                "Abstained:",
                row["abstained"],
            )

            print(
                "Evidence checked:",
                row["evidence_checked"],
            )

            print(
                "Elapsed:",
                round(
                    elapsed,
                    2,
                ),
                "seconds",
            )

        except Exception as exc:

            error_row = {
                "sample_id": sample.id,
                "category": sample.metadata.get(
                    "category"
                ),
                "error": type(
                    exc
                ).__name__,
                "message": str(exc),
            }

            print(
                "ERROR:",
                sample.id,
                error_row["error"],
            )

            print(
                error_row["message"]
            )

            # ----------------------------------
            # Do NOT write failed samples into
            # completed results.
            #
            # They can be retried later.
            # ----------------------------------

            if "429" in str(exc):
                print(
                    "Rate limit detected. "
                    "Stopping so existing results "
                    "remain intact."
                )
                break

            if (
                "Timeout" in type(exc).__name__
                or "timeout" in str(exc).lower()
            ):
                print(
                    "Timeout detected. "
                    "Stopping for safe resume."
                )
                break


print()
print(
    "Saved results:",
    len(completed),
)

print(
    "Output:",
    OUTPUT_PATH,
)
