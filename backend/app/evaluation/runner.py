from app.evaluation.generation_metrics import (
    abstention_detected,
    answer_relevance,
    citation_count,
    citation_grounded,
    context_coverage,
)
from app.evaluation.llm_judge import (
    LLMJudge,
)
from app.evaluation.retrieval_metrics import (
    ndcg_at_k,
    precision_at_k,
    recall_at_k,
    reciprocal_rank,
)
from app.evaluation.schemas import (
    EvaluationReport,
    EvaluationSample,
    GenerationEvaluationResult,
    RetrievalEvaluationResult,
)
from app.rag.engine import RAGEngine
from app.rag.generation_engine import (
    RAGGenerationEngine,
)
from app.rag.schemas import RAGQuery


class EvaluationRunner:
    """
    Runs retrieval and generation evaluations
    against the RAG system.
    """

    def __init__(
        self,
        rag_engine: RAGEngine | None = None,
    ):
        self.rag_engine = (
            rag_engine
            or RAGEngine()
        )

        self.llm_judge = LLMJudge()

    # ==========================================================
    # RETRIEVAL EVALUATION
    # ==========================================================

    def evaluate_retrieval(
        self,
        sample: EvaluationSample,
        *,
        retrieval_top_k: int = 5,
        rerank_top_k: int = 5,
        evaluation_k: int = 5,
    ) -> RetrievalEvaluationResult:
        """
        Evaluate retrieval quality for one sample.

        There are three separate controls:

        retrieval_top_k:
            Number of candidates returned by dense retrieval.

        rerank_top_k:
            Number of candidates returned by the reranker.

        evaluation_k:
            Number of reranked results used for retrieval metrics.

        Example:

            retrieval_top_k=5
            rerank_top_k=5
            evaluation_k=5

        evaluates the 5 -> 5 baseline.

        Example:

            retrieval_top_k=10
            rerank_top_k=5
            evaluation_k=5

        evaluates the 10 -> 5 candidate-pool variant.

        The ContextBuilder output is not used for retrieval metrics.
        """

        if retrieval_top_k <= 0:
            raise ValueError(
                "retrieval_top_k must be greater than zero."
            )

        if rerank_top_k <= 0:
            raise ValueError(
                "rerank_top_k must be greater than zero."
            )

        if evaluation_k <= 0:
            raise ValueError(
                "evaluation_k must be greater than zero."
            )

        if evaluation_k > rerank_top_k:
            raise ValueError(
                "evaluation_k cannot be greater than "
                "rerank_top_k."
            )

        # ------------------------------------------
        # Retrieve and rerank
        # ------------------------------------------

        rag_result = (
            self.rag_engine.retrieve_context(
                RAGQuery(
                    query=sample.question,
                    top_k=retrieval_top_k,
                    rerank_top_k=rerank_top_k,
                    project_id=sample.project_id,
                    organization_id=(
                        sample.organization_id
                    ),
                )
            )
        )

        # ------------------------------------------
        # Full reranked results
        # ------------------------------------------

        reranked_ids = list(
            rag_result.metadata.get(
                "reranked_ids",
                [],
            )
        )

        score_by_id = dict(
            rag_result.metadata.get(
                "reranked_scores",
                {},
            )
        )

        # ------------------------------------------
        # Evaluation result set
        #
        # Only the first evaluation_k reranked
        # candidates participate in metrics.
        # ------------------------------------------

        retrieved_ids = (
            reranked_ids[:evaluation_k]
        )

        score_by_id = {
            vector_id: score_by_id[vector_id]
            for vector_id in retrieved_ids
            if vector_id in score_by_id
        }

        # ------------------------------------------
        # Ground-truth relevant IDs
        # ------------------------------------------

        relevant_ids = set(
            sample.relevant_chunk_ids
            or sample.relevant_document_ids
        )

        # ------------------------------------------
        # Score analysis
        # ------------------------------------------

        scores = [
            score_by_id[vector_id]
            for vector_id in retrieved_ids
            if vector_id in score_by_id
        ]

        top_score = (
            scores[0]
            if len(scores) >= 1
            else None
        )

        second_score = (
            scores[1]
            if len(scores) >= 2
            else None
        )

        score_margin = (
            top_score - second_score
            if (
                top_score is not None
                and second_score is not None
            )
            else None
        )

        # ------------------------------------------
        # Relevant scores
        # ------------------------------------------

        relevant_scores = {
            chunk_id: score_by_id[chunk_id]
            for chunk_id in (
                sample.relevant_chunk_ids
            )
            if chunk_id in score_by_id
        }

        # ------------------------------------------
        # Hard-negative scores
        # ------------------------------------------

        hard_negative_scores = {
            chunk_id: score_by_id[chunk_id]
            for chunk_id in (
                sample.hard_negative_chunk_ids
            )
            if chunk_id in score_by_id
        }

        # ------------------------------------------
        # Relevant vs hard-negative separation
        # ------------------------------------------

        hard_negative_separation = None

        relevant_above_hard_negative = None

        if (
            relevant_scores
            and hard_negative_scores
        ):
            best_relevant_score = max(
                relevant_scores.values()
            )

            best_hard_negative_score = max(
                hard_negative_scores.values()
            )

            hard_negative_separation = (
                best_relevant_score
                - best_hard_negative_score
            )

            relevant_above_hard_negative = (
                best_relevant_score
                > best_hard_negative_score
            )

        # ------------------------------------------
        # Unanswerable evaluation
        # ------------------------------------------

        if not sample.is_answerable:
            return RetrievalEvaluationResult(
                sample_id=sample.id,
                retrieved_ids=retrieved_ids,
                relevant_ids=relevant_ids,
                recall_at_k=0.0,
                precision_at_k=0.0,
                reciprocal_rank=0.0,
                ndcg_at_k=0.0,
                k=evaluation_k,
                unanswerable_correct=(
                    len(retrieved_ids) == 0
                ),
                hard_negative_ids=set(
                    sample.hard_negative_chunk_ids
                ),
                hard_negative_scores=(
                    hard_negative_scores
                ),
                relevant_scores=(
                    relevant_scores
                ),
                hard_negative_separation=(
                    hard_negative_separation
                ),
                relevant_above_hard_negative=(
                    relevant_above_hard_negative
                ),
                top_score=top_score,
                second_score=second_score,
                score_margin=score_margin,
            )

        # ------------------------------------------
        # Normal answerable evaluation
        # ------------------------------------------

        return RetrievalEvaluationResult(
            sample_id=sample.id,
            retrieved_ids=retrieved_ids,
            relevant_ids=relevant_ids,
            recall_at_k=recall_at_k(
                retrieved_ids,
                relevant_ids,
                evaluation_k,
            ),
            precision_at_k=precision_at_k(
                retrieved_ids,
                relevant_ids,
                evaluation_k,
            ),
            reciprocal_rank=reciprocal_rank(
                retrieved_ids,
                relevant_ids,
            ),
            ndcg_at_k=ndcg_at_k(
                retrieved_ids,
                relevant_ids,
                evaluation_k,
            ),
            k=evaluation_k,
            unanswerable_correct=True,
            hard_negative_ids=set(
                sample.hard_negative_chunk_ids
            ),
            hard_negative_scores=(
                hard_negative_scores
            ),
            relevant_scores=(
                relevant_scores
            ),
            hard_negative_separation=(
                hard_negative_separation
            ),
            relevant_above_hard_negative=(
                relevant_above_hard_negative
            ),
            top_score=top_score,
            second_score=second_score,
            score_margin=score_margin,
        )

    # ==========================================================
    # GENERATION EVALUATION
    # ==========================================================

    def evaluate_generation(
        self,
        sample: EvaluationSample,
        *,
        provider: str,
        model: str,
        temperature: float = 0.2,
        top_k: int = 5,
        rerank_top_k: int = 3,
    ) -> GenerationEvaluationResult:
        """
        Generate an answer using the RAG pipeline and
        evaluate the generated answer.

        Generation keeps its own retrieval/reranking
        configuration and continues to use the final
        ContextBuilder output.
        """

        generation_engine = (
            RAGGenerationEngine(
                rag_engine=self.rag_engine,
            )
        )

        response, rag_result = (
            generation_engine.generate(
                request=RAGQuery(
                    query=sample.question,
                    top_k=top_k,
                    rerank_top_k=rerank_top_k,
                    project_id=sample.project_id,
                    organization_id=(
                        sample.organization_id
                    ),
                ),
                provider=provider,
                model=model,
                temperature=temperature,
            )
        )

        answer = response.content

        # ------------------------------------------
        # Answerability / abstention
        # ------------------------------------------

        abstained = (
            abstention_detected(
                answer,
            )
        )

        abstention_correct = (
            abstained
            if not sample.is_answerable
            else not abstained
        )

        # ------------------------------------------
        # Reference-answer relevance
        # ------------------------------------------

        relevance_score = (
            answer_relevance(
                answer,
                sample.reference_answer,
            )
        )

        # ------------------------------------------
        # Context coverage
        # ------------------------------------------

        context_coverage_score = (
            context_coverage(
                answer,
                rag_result.context.text,
            )
        )

        # ------------------------------------------
        # Citation evaluation
        #
        # Citations refer to the final context
        # supplied to the LLM.
        # ------------------------------------------

        sources = (
            rag_result.context.sources
        )

        citation_count_value = (
            citation_count(
                answer,
            )
        )

        citation_grounded_value = (
            citation_grounded(
                answer,
                len(sources),
            )
        )

        # ------------------------------------------
        # Semantic LLM judge
        # ------------------------------------------

        judge_result = (
            self.llm_judge.evaluate(
                question=sample.question,
                answer=answer,
                context=(
                    rag_result.context.text
                ),
                provider=provider,
                model=model,
            )
        )

        # ------------------------------------------
        # Result
        # ------------------------------------------

        return GenerationEvaluationResult(
            sample_id=sample.id,
            answer=answer,
            reference_answer=(
                sample.reference_answer
            ),
            relevance_score=(
                relevance_score
            ),
            context_coverage_score=(
                context_coverage_score
            ),
            citation_count=(
                citation_count_value
            ),
            citation_grounded=(
                citation_grounded_value
            ),
            semantic_relevance_score=(
                judge_result.answer_relevance
            ),
            faithfulness_score=(
                judge_result.faithfulness
            ),
            groundedness_score=(
                judge_result.groundedness
            ),
            judge_explanation=(
                judge_result.explanation
            ),
            abstention_detected=(
                abstained
            ),
            abstention_correct=(
                abstention_correct
            ),
            metadata={
                "source_count": len(
                    sources
                ),

                "retrieved_count": (
                    rag_result.metadata.get(
                        "retrieved_count",
                        0,
                    )
                ),

                "reranked_count": (
                    rag_result.metadata.get(
                        "reranked_count",
                        0,
                    )
                ),

                "context_source_count": (
                    rag_result.metadata.get(
                        "source_count",
                        0,
                    )
                ),

                "model": model,

                "provider": provider,

                "temperature": temperature,

                "judge_model": model,
            },
        )

    # ==========================================================
    # GENERATION DATASET EVALUATION
    # ==========================================================

    def evaluate_generation_dataset(
        self,
        samples: list[EvaluationSample],
        *,
        provider: str,
        model: str,
        temperature: float = 0.2,
        top_k: int = 5,
        rerank_top_k: int = 3,
        dataset_name: str = (
            "generation-benchmark"
        ),
    ) -> EvaluationReport:
        """
        Evaluate generation quality across an
        entire benchmark dataset.
        """

        results: list[
            GenerationEvaluationResult
        ] = []

        # ------------------------------------------
        # Evaluate each sample
        # ------------------------------------------

        for sample in samples:
            result = (
                self.evaluate_generation(
                    sample,
                    provider=provider,
                    model=model,
                    temperature=temperature,
                    top_k=top_k,
                    rerank_top_k=rerank_top_k,
                )
            )

            results.append(
                result
            )

        # ------------------------------------------
        # Abstention accuracy
        # ------------------------------------------

        abstention_accuracy = (
            sum(
                1
                for result in results
                if result.abstention_correct
            )
            / len(results)
            if results
            else 0.0
        )

        # ------------------------------------------
        # Mean reference relevance
        # ------------------------------------------

        relevance_scores = [
            result.relevance_score
            for result in results
            if result.relevance_score
            is not None
        ]

        if relevance_scores:
            mean_relevance = (
                sum(relevance_scores)
                / len(relevance_scores)
            )
        else:
            mean_relevance = 0.0

        # ------------------------------------------
        # Mean context coverage
        # ------------------------------------------

        coverage_scores = [
            result.context_coverage_score
            for result in results
        ]

        if coverage_scores:
            mean_context_coverage = (
                sum(coverage_scores)
                / len(coverage_scores)
            )
        else:
            mean_context_coverage = 0.0

        # ------------------------------------------
        # Semantic judge metrics
        # ------------------------------------------

        semantic_relevance_scores = [
            result.semantic_relevance_score
            for result in results
            if result.semantic_relevance_score
            is not None
        ]

        faithfulness_scores = [
            result.faithfulness_score
            for result in results
            if result.faithfulness_score
            is not None
        ]

        groundedness_scores = [
            result.groundedness_score
            for result in results
            if result.groundedness_score
            is not None
        ]

        mean_semantic_relevance = (
            sum(
                semantic_relevance_scores
            )
            / len(
                semantic_relevance_scores
            )
            if semantic_relevance_scores
            else 0.0
        )

        mean_faithfulness = (
            sum(
                faithfulness_scores
            )
            / len(
                faithfulness_scores
            )
            if faithfulness_scores
            else 0.0
        )

        mean_groundedness = (
            sum(
                groundedness_scores
            )
            / len(
                groundedness_scores
            )
            if groundedness_scores
            else 0.0
        )

        # ------------------------------------------
        # Citation-grounded accuracy
        # ------------------------------------------

        citation_grounded_results = [
            result
            for result in results
            if result.metadata.get(
                "source_count",
                0,
            ) > 0
        ]

        if citation_grounded_results:
            citation_grounded_accuracy = (
                sum(
                    1
                    for result in (
                        citation_grounded_results
                    )
                    if result.citation_grounded
                )
                / len(
                    citation_grounded_results
                )
            )
        else:
            citation_grounded_accuracy = 0.0

        # ------------------------------------------
        # Total citations
        # ------------------------------------------

        total_citations = sum(
            result.citation_count
            for result in results
        )

        # ------------------------------------------
        # Aggregate source statistics
        # ------------------------------------------

        total_sources = sum(
            result.metadata.get(
                "source_count",
                0,
            )
            for result in results
        )

        total_retrieved = sum(
            result.metadata.get(
                "retrieved_count",
                0,
            )
            for result in results
        )

        total_reranked = sum(
            result.metadata.get(
                "reranked_count",
                0,
            )
            for result in results
        )

        # ------------------------------------------
        # Final report
        # ------------------------------------------

        return EvaluationReport(
            dataset_name=dataset_name,
            sample_count=len(results),
            generation_results=results,
            metadata={
                "provider": provider,

                "model": model,

                "temperature": temperature,

                "top_k": top_k,

                "rerank_top_k": rerank_top_k,

                "mean_relevance": (
                    mean_relevance
                ),

                "mean_context_coverage": (
                    mean_context_coverage
                ),

                "mean_semantic_relevance": (
                    mean_semantic_relevance
                ),

                "mean_faithfulness": (
                    mean_faithfulness
                ),

                "mean_groundedness": (
                    mean_groundedness
                ),

                "citation_grounded_accuracy": (
                    citation_grounded_accuracy
                ),

                "total_citations": (
                    total_citations
                ),

                "abstention_accuracy": (
                    abstention_accuracy
                ),

                "total_sources": (
                    total_sources
                ),

                "total_retrieved": (
                    total_retrieved
                ),

                "total_reranked": (
                    total_reranked
                ),
            },
        )

    # ==========================================================
    # RETRIEVAL DATASET EVALUATION
    # ==========================================================

    def evaluate_dataset(
        self,
        samples: list[EvaluationSample],
        *,
        dataset_name: str = (
            "retrieval-benchmark"
        ),
        retrieval_top_k: int = 5,
        rerank_top_k: int = 5,
        evaluation_k: int = 5,
    ) -> EvaluationReport:
        """
        Evaluate an entire retrieval benchmark dataset.

        Parameters:

        retrieval_top_k:
            Number of dense retrieval candidates.

        rerank_top_k:
            Number of candidates passed out by the reranker.

        evaluation_k:
            Number of reranked results used for
            Recall@K, Precision@K, MRR, and NDCG@K.

        Examples:

            5 -> 5 -> evaluate 5

            retrieval_top_k=5
            rerank_top_k=5
            evaluation_k=5

            10 -> 5 -> evaluate 5

            retrieval_top_k=10
            rerank_top_k=5
            evaluation_k=5
        """

        if retrieval_top_k <= 0:
            raise ValueError(
                "retrieval_top_k must be greater than zero."
            )

        if rerank_top_k <= 0:
            raise ValueError(
                "rerank_top_k must be greater than zero."
            )

        if evaluation_k <= 0:
            raise ValueError(
                "evaluation_k must be greater than zero."
            )

        if evaluation_k > rerank_top_k:
            raise ValueError(
                "evaluation_k cannot be greater than "
                "rerank_top_k."
            )

        # ------------------------------------------
        # Run each sample
        # ------------------------------------------

        results = [
            self.evaluate_retrieval(
                sample,
                retrieval_top_k=retrieval_top_k,
                rerank_top_k=rerank_top_k,
                evaluation_k=evaluation_k,
            )
            for sample in samples
        ]

        # ------------------------------------------
        # Split answerable / unanswerable
        # ------------------------------------------

        answerable_results = [
            result
            for sample, result in zip(
                samples,
                results,
            )
            if sample.is_answerable
        ]

        unanswerable_results = [
            result
            for sample, result in zip(
                samples,
                results,
            )
            if not sample.is_answerable
        ]

        # ------------------------------------------
        # Retrieval aggregates
        # ------------------------------------------

        count = len(
            answerable_results
        )

        if count:
            mean_recall = (
                sum(
                    result.recall_at_k
                    for result in (
                        answerable_results
                    )
                )
                / count
            )

            mean_precision = (
                sum(
                    result.precision_at_k
                    for result in (
                        answerable_results
                    )
                )
                / count
            )

            mean_mrr = (
                sum(
                    result.reciprocal_rank
                    for result in (
                        answerable_results
                    )
                )
                / count
            )

            mean_ndcg = (
                sum(
                    result.ndcg_at_k
                    for result in (
                        answerable_results
                    )
                )
                / count
            )

        else:
            mean_recall = 0.0
            mean_precision = 0.0
            mean_mrr = 0.0
            mean_ndcg = 0.0

        # ------------------------------------------
        # Unanswerable accuracy
        # ------------------------------------------

        if unanswerable_results:
            unanswerable_accuracy = (
                sum(
                    1
                    for result in (
                        unanswerable_results
                    )
                    if result.unanswerable_correct
                )
                / len(
                    unanswerable_results
                )
            )
        else:
            unanswerable_accuracy = 0.0

        # ------------------------------------------
        # Hard-negative evaluation
        # ------------------------------------------

        hard_negative_results = [
            result
            for result in answerable_results
            if (
                result.relevant_above_hard_negative
                is not None
                and result.hard_negative_separation
                is not None
            )
        ]

        if hard_negative_results:
            hard_negative_accuracy = (
                sum(
                    1
                    for result in (
                        hard_negative_results
                    )
                    if (
                        result.relevant_above_hard_negative
                    )
                )
                / len(
                    hard_negative_results
                )
            )

            mean_hard_negative_separation = (
                sum(
                    result.hard_negative_separation
                    for result in (
                        hard_negative_results
                    )
                    if (
                        result.hard_negative_separation
                        is not None
                    )
                )
                / len(
                    hard_negative_results
                )
            )
        else:
            hard_negative_accuracy = 0.0

            mean_hard_negative_separation = (
                0.0
            )

        # ------------------------------------------
        # Score-margin aggregates
        # ------------------------------------------

        answerable_margins = [
            result.score_margin
            for result in answerable_results
            if result.score_margin
            is not None
        ]

        unanswerable_margins = [
            result.score_margin
            for result in unanswerable_results
            if result.score_margin
            is not None
        ]

        mean_answerable_margin = (
            sum(answerable_margins)
            / len(answerable_margins)
            if answerable_margins
            else 0.0
        )

        mean_unanswerable_margin = (
            sum(unanswerable_margins)
            / len(unanswerable_margins)
            if unanswerable_margins
            else 0.0
        )

        # ------------------------------------------
        # Final retrieval report
        # ------------------------------------------

        return EvaluationReport(
            dataset_name=dataset_name,
            sample_count=len(results),
            retrieval_results=results,
            metadata={
                "retrieval_top_k": (
                    retrieval_top_k
                ),

                "rerank_top_k": (
                    rerank_top_k
                ),

                "evaluation_k": (
                    evaluation_k
                ),

                # Keep "k" for compatibility with
                # older code that reads report.metadata["k"].
                "k": evaluation_k,

                "answerable_samples": (
                    len(answerable_results)
                ),

                "unanswerable_samples": (
                    len(unanswerable_results)
                ),

                "mean_recall_at_k": (
                    mean_recall
                ),

                "mean_precision_at_k": (
                    mean_precision
                ),

                "mean_mrr": (
                    mean_mrr
                ),

                "mean_ndcg_at_k": (
                    mean_ndcg
                ),

                "unanswerable_accuracy": (
                    unanswerable_accuracy
                ),

                "hard_negative_samples": (
                    len(
                        hard_negative_results
                    )
                ),

                "hard_negative_accuracy": (
                    hard_negative_accuracy
                ),

                "mean_hard_negative_separation": (
                    mean_hard_negative_separation
                ),

                "mean_answerable_score_margin": (
                    mean_answerable_margin
                ),

                "mean_unanswerable_score_margin": (
                    mean_unanswerable_margin
                ),
            },
        )