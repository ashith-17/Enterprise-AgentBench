from app.evaluation.corpus import EvaluationCorpus
from app.evaluation.dataset import EvaluationDataset
from app.rag.engine import RAGEngine
from app.rag.schemas import RAGQuery
from app.retrieval.query_variants import (
    generate_query_variants,
)


DATASET = EvaluationDataset(
    "evaluation_data/retrieval/benchmark_v2.jsonl"
)

SAMPLES = {
    sample.id: sample
    for sample in DATASET.load()
}


def test_q003_relevant_evidence_survives_rerank():
    sample = SAMPLES["q003"]

    result = RAGEngine().retrieve_context(
        RAGQuery(
            query=sample.question,
            top_k=10,
            rerank_top_k=10,
            project_id=sample.project_id,
            organization_id=sample.organization_id,
        )
    )

    relevant = set(
        sample.relevant_chunk_ids
    )

    assert (
        relevant
        & set(result.metadata["reranked_ids"])
    ), (
        "q003 relevant evidence should remain "
        "in reranked top-10."
    )


def test_q016_gold_evidence_contains_custom_pricing():
    sample = SAMPLES["q016"]

    relevant_ids = set(
        sample.relevant_chunk_ids
    )

    chunks = (
        EvaluationCorpus().list_chunks()
    )

    context = "\n\n".join(
        chunk["text"]
        for chunk in chunks
        if chunk["id"] in relevant_ids
    )

    # Corpus text may contain tabs/newlines between
    # words, so normalize whitespace before matching.
    normalized_context = " ".join(
        context.split()
    )

    assert "Custom pricing" in normalized_context

    assert sample.reference_answer == (
        "The Enterprise plan has custom pricing."
    )


def test_q022_selective_multi_query_recovers_both_chunks():
    sample = SAMPLES["q022"]

    variants = generate_query_variants(
        sample.question
    )

    result = RAGEngine().retrieve_context(
        RAGQuery(
            query=sample.question,
            top_k=10,
            rerank_top_k=10,
            project_id=sample.project_id,
            organization_id=sample.organization_id,
            query_variants=variants,
            use_multi_query=False,
            per_query_top_k=5,
        )
    )

    relevant = set(
        sample.relevant_chunk_ids
    )

    retrieved = set(
        result.metadata["retrieved_ids"]
    )

    assert relevant <= retrieved, (
        "q022 selective multi-query should "
        "recover both relevant chunks."
    )

    assert result.metadata[
        "multi_query"
    ]["enabled"] is True


def test_q025_retrieval_produces_evidence_for_abstention_check():
    sample = SAMPLES["q025"]

    result = RAGEngine().retrieve_context(
        RAGQuery(
            query=sample.question,
            top_k=10,
            rerank_top_k=10,
            project_id=sample.project_id,
            organization_id=sample.organization_id,
        )
    )

    evidence = result.metadata[
        "reranked_evidence"
    ]

    assert evidence, (
        "q025 should produce reranked evidence "
        "for the evidence-sufficiency gate."
    )


def test_q028_selective_multi_query_is_triggered():
    sample = SAMPLES["q028"]

    variants = generate_query_variants(
        sample.question
    )

    result = RAGEngine().retrieve_context(
        RAGQuery(
            query=sample.question,
            top_k=10,
            rerank_top_k=10,
            project_id=sample.project_id,
            organization_id=sample.organization_id,
            query_variants=variants,
            use_multi_query=False,
            per_query_top_k=5,
        )
    )

    assert result.metadata[
        "multi_query"
    ]["enabled"] is True

    assert len(
        result.metadata[
            "reranked_evidence"
        ]
    ) == 10