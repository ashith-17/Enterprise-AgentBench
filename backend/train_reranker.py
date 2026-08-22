import json
from pathlib import Path

from sentence_transformers import CrossEncoder
from sentence_transformers.cross_encoder.evaluation import (
    CrossEncoderClassificationEvaluator,
)
from sentence_transformers.readers import InputExample
from torch.utils.data import DataLoader


BASE_MODEL = (
    "cross-encoder/ms-marco-MiniLM-L-6-v2"
)

TRAIN_PATH = Path(
    "evaluation_data/reranking/train.jsonl"
)

VALIDATION_PATH = Path(
    "evaluation_data/reranking/validation.jsonl"
)

OUTPUT_DIR = Path(
    "evaluation_data/reranking/"
    "checkpoints/nimbus-reranker-v1"
)


def load_training_examples(
    path: Path,
) -> list[InputExample]:
    """
    Load query/positive/negative rows and convert
    them into binary CrossEncoder training examples.
    """

    rows = [
        json.loads(line)
        for line in path.read_text(
            encoding="utf-8-sig"
        ).splitlines()
        if line.strip()
    ]

    examples: list[InputExample] = []

    for row in rows:

        examples.append(
            InputExample(
                texts=[
                    row["query"],
                    row["positive"],
                ],
                label=1.0,
            )
        )

        examples.append(
            InputExample(
                texts=[
                    row["query"],
                    row["negative"],
                ],
                label=0.0,
            )
        )

    return examples


def load_validation_pairs(
    path: Path,
):
    """
    Load validation data into the current
    CrossEncoderClassificationEvaluator format.
    """

    rows = [
        json.loads(line)
        for line in path.read_text(
            encoding="utf-8-sig"
        ).splitlines()
        if line.strip()
    ]

    sentence_pairs = []
    labels = []

    for row in rows:

        sentence_pairs.append(
            [
                row["query"],
                row["positive"],
            ]
        )

        labels.append(1)

        sentence_pairs.append(
            [
                row["query"],
                row["negative"],
            ]
        )

        labels.append(0)

    return (
        sentence_pairs,
        labels,
    )


def main() -> None:

    print(
        "Loading base model:",
        BASE_MODEL,
    )

    model = CrossEncoder(
        BASE_MODEL,
        num_labels=1,
    )

    # ------------------------------------------
    # Training data
    # ------------------------------------------

    train_examples = (
        load_training_examples(
            TRAIN_PATH
        )
    )

    train_dataloader = DataLoader(
        train_examples,
        shuffle=True,
        batch_size=4,
    )

    # ------------------------------------------
    # Validation data
    # ------------------------------------------

    (
        sentence_pairs,
        labels,
    ) = load_validation_pairs(
        VALIDATION_PATH
    )

    evaluator = (
        CrossEncoderClassificationEvaluator(
            sentence_pairs=sentence_pairs,
            labels=labels,
            name="nimbus-validation",
        )
    )

    # ------------------------------------------
    # Output
    # ------------------------------------------

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    print(
        "Training examples:",
        len(train_examples),
    )

    print(
        "Validation examples:",
        len(labels),
    )

    print(
        "Output:",
        OUTPUT_DIR,
    )

    print()

    # ------------------------------------------
    # Fine-tuning
    # ------------------------------------------

    model.fit(
        train_dataloader=train_dataloader,
        evaluator=evaluator,
        epochs=2,
        warmup_steps=2,
        optimizer_params={
            "lr": 2e-5,
        },
        output_path=str(
            OUTPUT_DIR
        ),
        save_best_model=False,
        show_progress_bar=True,
    )

    # Explicitly save the final fine-tuned model.
    model.save(
      str(OUTPUT_DIR)
    )

    print(
        "Model files saved:",
        list(OUTPUT_DIR.iterdir()),
    )

    print()
    print(
        "Fine-tuning complete."
    )

    print(
        "Checkpoint:",
        OUTPUT_DIR,
    )


if __name__ == "__main__":
    main()