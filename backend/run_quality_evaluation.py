import json
import time
from pathlib import Path

from app.evaluation.dataset import EvaluationDataset
from app.evaluation.llm_judge import LLMJudge


INPUT_PATH = Path(
    "evaluation_data/generation/final_results.jsonl"
)

OUTPUT_PATH = Path(
    "evaluation_data/generation/quality_results.jsonl"
)

DATASET_PATH = (
    "evaluation_data/retrieval/benchmark_v2.jsonl"
)

PROVIDER = "groq"
MODEL = "openai/gpt-oss-120b"


OUTPUT_PATH.parent.mkdir(
    parents=True,
    exist_ok=True,
)


# ------------------------------------------
# Load benchmark samples
# ------------------------------------------

samples = {
    sample.id: sample
    for sample in EvaluationDataset(
        DATASET_PATH
    ).load()
}


# ------------------------------------------
# Load saved generation results
# ------------------------------------------

generation_rows = [
    json.loads(line)
    for line in INPUT_PATH.read_text(
        encoding="utf-8"
    ).splitlines()
    if line.strip()
]


# ------------------------------------------
# Load already completed quality judgments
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


judge = LLMJudge()


print(
    "Generation results:",
    len(generation_rows),
)

print(
    "Quality results already completed:",
    len(completed),
)


with OUTPUT_PATH.open(
    "a",
    encoding="utf-8",
) as output_file:

    for generation_row in generation_rows:

        sample_id = generation_row[
            "sample_id"
        ]

        if sample_id in completed:
            print(
                "SKIP",
                sample_id,
                "(already completed)",
            )
            continue

        sample = samples.get(
            sample_id
        )

        if sample is None:
            print(
                "SKIP",
                sample_id,
                "(sample not found)",
            )
            continue

        print()
        print("=" * 70)
        print(
            "Evaluating:",
            sample_id,
            sample.metadata.get(
                "category"
            ),
        )

        # --------------------------------------
        # If the system abstained, do not score
        # the generated-answer quality metrics.
        # --------------------------------------

        if generation_row.get(
            "abstained",
            False,
        ):
            row = {
                "sample_id": sample_id,
                "category": sample.metadata.get(
                    "category"
                ),
                "abstained": True,
                "scored": False,
                "answer_relevance": None,
                "faithfulness": None,
                "groundedness": None,
                "explanation": (
                    "Generation was "
                    "abstained."
                ),
            }

            output_file.write(
                json.dumps(
                    row,
                    ensure_ascii=False,
                )
                + "\n"
            )

            output_file.flush()

            completed[sample_id] = row

            print(
                "ABSTAINED - quality scoring skipped"
            )

            continue

        # --------------------------------------
        # Get saved evidence
        #
        # We use the actual reranked evidence
        # from the RAG result. The final_results
        # file only stores the reranked IDs, so
        # reconstruct the evidence from the corpus.
        # --------------------------------------

        from app.evaluation.corpus import (
            EvaluationCorpus,
        )

        corpus_chunks = (
            EvaluationCorpus().list_chunks()
        )

        chunk_map = {
            chunk["id"]: chunk
            for chunk in corpus_chunks
        }

        evidence_sections = []

        for index, chunk_id in enumerate(
            generation_row.get(
                "reranked_ids",
                [],
            ),
            start=1,
        ):

            chunk = chunk_map.get(
                chunk_id
            )

            if chunk is None:
                continue

            evidence_sections.append(
                "[Source "
                + str(index)
                + "]\n"
                + chunk["text"]
            )

        context = "\n\n".join(
            evidence_sections
        )

        # --------------------------------------
        # Evaluate generated answer
        # --------------------------------------

        start = time.perf_counter()

        try:

            judged = judge.evaluate(
                question=sample.question,
                answer=generation_row[
                    "answer"
                ],
                context=context,
                provider=PROVIDER,
                model=MODEL,
            )

            elapsed = (
                time.perf_counter()
                - start
            )

            row = {
                "sample_id": sample_id,
                "category": sample.metadata.get(
                    "category"
                ),
                "abstained": False,
                "scored": True,
                "answer_relevance": (
                    judged.answer_relevance
                ),
                "faithfulness": (
                    judged.faithfulness
                ),
                "groundedness": (
                    judged.groundedness
                ),
                "explanation": (
                    judged.explanation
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

            completed[sample_id] = row

            print(
                "Completed:",
                sample_id,
            )

            print(
                "Relevance:",
                judged.answer_relevance,
            )

            print(
                "Faithfulness:",
                judged.faithfulness,
            )

            print(
                "Groundedness:",
                judged.groundedness,
            )

        except Exception as exc:

            print(
                "ERROR:",
                sample_id,
                type(exc).__name__,
            )

            print(
                str(exc)
            )

            print(
                "Stopping. Existing quality "
                "results remain saved."
            )

            break


print()
print(
    "Saved quality results:",
    len(completed),
)

print(
    "Output:",
    OUTPUT_PATH,
)
