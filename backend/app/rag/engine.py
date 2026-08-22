from app.context.builder import ContextBuilder
from app.rag.schemas import (
    RAGQuery,
    RAGResult,
)
from app.reranking.engine import (
    RerankerEngine,
)
from app.reranking.schemas import (
    RerankCandidate,
    RerankQuery,
)
from app.retrieval.candidate_generation import (
    CandidateGenerationEngine,
)
from app.retrieval.confidence import (
    RetrievalConfidenceEvaluator,
    RetrievalConfidencePolicy,
)
from app.retrieval.query_complexity import (
    QueryComplexityAnalyzer,
)
from app.retrieval.schemas import (
    RetrievalQuery,
)


class RAGEngine:
    """
    Orchestrates candidate generation, reranking,
    confidence evaluation, and context construction.
    """

    def __init__(
        self,
        candidate_generation_engine: (
            CandidateGenerationEngine | None
        ) = None,
        reranker_engine: RerankerEngine | None = None,
        context_builder: ContextBuilder | None = None,
        confidence_evaluator: (
            RetrievalConfidenceEvaluator | None
        ) = None,
        query_complexity_analyzer: (
            QueryComplexityAnalyzer | None
        ) = None,
    ):
        self.candidate_generation_engine = (
            candidate_generation_engine
            or CandidateGenerationEngine()
        )

        self.reranker_engine = (
            reranker_engine
            or RerankerEngine(
                reranker="fine_tuned_cross_encoder",
            )
        )

        self.context_builder = (
            context_builder
            or ContextBuilder()
        )

        self.confidence_evaluator = (
            confidence_evaluator
            or RetrievalConfidenceEvaluator(
                RetrievalConfidencePolicy()
            )
        )

        self.query_complexity_analyzer = (
            query_complexity_analyzer
            or QueryComplexityAnalyzer()
        )

    def retrieve_context(
        self,
        request: RAGQuery,
    ) -> RAGResult:
        """
        Generate candidates, rerank them, evaluate
        retrieval confidence, and build final context.
        """

        # ------------------------------------------
        # Build retrieval query
        # ------------------------------------------

        retrieval_query = RetrievalQuery(
            query=request.query,
            top_k=request.top_k,
            project_id=request.project_id,
            organization_id=(
                request.organization_id
            ),
            metadata_filter=(
                request.metadata_filter
            ),
        )

        # ------------------------------------------
        # Analyze query complexity
        # ------------------------------------------

        complexity = (
            self.query_complexity_analyzer.analyze(
                request.query,
            )
        )

        # ------------------------------------------
        # Decide whether multi-query retrieval
        # should be used.
        #
        # Explicit request always wins.
        #
        # Otherwise, activate multi-query only when:
        #   1. query structure suggests complexity
        #   2. query variants are available
        # ------------------------------------------

        should_use_multi_query = (
            request.use_multi_query
            or (
                complexity.trigger_multi_query
                and bool(
                    request.query_variants
                )
            )
        )

        # ------------------------------------------
        # Candidate generation
        # ------------------------------------------

        retrieval_results = (
            self.candidate_generation_engine.retrieve(
                retrieval_query,
                query_variants=(
                    request.query_variants
                ),
                use_multi_query=(
                    should_use_multi_query
                ),
                per_query_top_k=(
                    request.per_query_top_k
                ),
            )
        )

        # ------------------------------------------
        # Build reranker candidates
        # ------------------------------------------

        candidates = [
            RerankCandidate(
                id=result.id,
                text=result.text,
                retrieval_score=result.score,
                metadata=result.metadata,
            )
            for result in retrieval_results
        ]

        # ------------------------------------------
        # Reranking
        # ------------------------------------------

        reranked_results = (
            self.reranker_engine.rerank(
                RerankQuery(
                    query=request.query,
                    candidates=candidates,
                    top_k=request.rerank_top_k,
                )
            )
        )

        # ------------------------------------------
        # Extract reranker scores
        # ------------------------------------------

        rerank_scores = [
            result.rerank_score
            for result in reranked_results
        ]

        # ------------------------------------------
        # Confidence evaluation
        # ------------------------------------------

        confidence = (
            self.confidence_evaluator.evaluate(
                scores=rerank_scores,
            )
        )

        # ------------------------------------------
        # Preserve COMPLETE reranked evidence
        #
        # Evidence evaluation can use all reranked
        # candidates, while generation context may
        # intentionally be limited to fewer chunks.
        # ------------------------------------------

        reranked_evidence = [
            {
                "id": result.id,
                "text": result.text,
                "retrieval_score": (
                    result.retrieval_score
                ),
                "rerank_score": (
                    result.rerank_score
                ),
                "metadata": dict(
                    result.metadata,
                ),
            }
            for result in reranked_results
        ]

        # ------------------------------------------
        # Build final generation context
        #
        # ContextBuilder controls the final number
        # of chunks exposed to the generation layer.
        # ------------------------------------------

        context = self.context_builder.build(
            reranked_results,
        )

        # ------------------------------------------
        # Preserve retrieval information
        # ------------------------------------------

        retrieved_ids = [
            result.id
            for result in retrieval_results
        ]

        retrieved_scores = {
            result.id: result.score
            for result in retrieval_results
        }

        reranked_ids = [
            result.id
            for result in reranked_results
        ]

        reranked_scores = {
            result.id: result.rerank_score
            for result in reranked_results
        }

        # ------------------------------------------
        # Final result
        # ------------------------------------------

        return RAGResult(
            query=request.query,
            context=context,
            metadata={
                # ------------------------------
                # Dense / candidate retrieval
                # ------------------------------

                "retrieved_count": (
                    len(retrieval_results)
                ),

                "retrieved_ids": (
                    retrieved_ids
                ),

                "retrieved_scores": (
                    retrieved_scores
                ),

                # ------------------------------
                # Reranking
                # ------------------------------

                "reranked_count": (
                    len(reranked_results)
                ),

                "reranked_ids": (
                    reranked_ids
                ),

                "reranked_scores": (
                    reranked_scores
                ),

                "reranked_evidence": (
                    reranked_evidence
                ),

                # ------------------------------
                # Final context
                # ------------------------------

                "source_count": (
                    len(context.sources)
                ),

                # ------------------------------
                # Query complexity
                # ------------------------------

                "query_complexity": {
                    "is_multi_part": (
                        complexity.is_multi_part
                    ),
                    "is_comparison": (
                        complexity.is_comparison
                    ),
                    "is_relationship": (
                        complexity.is_relationship
                    ),
                    "trigger_multi_query": (
                        complexity.trigger_multi_query
                    ),
                },

                # ------------------------------
                # Multi-query
                # ------------------------------

                "multi_query": {
                    "enabled": (
                        should_use_multi_query
                    ),
                    "explicit": (
                        request.use_multi_query
                    ),
                    "triggered_by_complexity": (
                        complexity.trigger_multi_query
                    ),
                    "variant_count": len(
                        request.query_variants
                        or []
                    ),
                    "per_query_top_k": (
                        request.per_query_top_k
                    ),
                },

                # ------------------------------
                # Confidence
                # ------------------------------

                "confidence": {
                    "confident": (
                        confidence.confident
                    ),
                    "top_score": (
                        confidence.top_score
                    ),
                    "second_score": (
                        confidence.second_score
                    ),
                    "score_margin": (
                        confidence.score_margin
                    ),
                    "source_count": (
                        confidence.source_count
                    ),
                    "reasons": (
                        confidence.reasons
                    ),
                },
            },
        )