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
from app.retrieval.multi_query import (
    MultiQueryRetriever,
)


class MultiQueryRAGEngine:
    """
    Experimental RAG pipeline using multi-query retrieval.

    Pipeline:

        multiple queries
            ↓
        dense retrieval
            ↓
        merge + deduplicate
            ↓
        reranker
            ↓
        context builder
    """

    def __init__(
        self,
        multi_query_retriever: (
            MultiQueryRetriever | None
        ) = None,
        reranker_engine: (
            RerankerEngine | None
        ) = None,
        context_builder: (
            ContextBuilder | None
        ) = None,
    ):
        self.multi_query_retriever = (
            multi_query_retriever
            or MultiQueryRetriever()
        )

        self.reranker_engine = (
            reranker_engine
            or RerankerEngine()
        )

        self.context_builder = (
            context_builder
            or ContextBuilder()
        )

    def retrieve_context(
        self,
        request: RAGQuery,
        *,
        queries: list[str] | None = None,
        retrieval_top_k: int = 5,
        rerank_top_k: int = 5,
    ) -> RAGResult:
        """
        Retrieve context using multiple query formulations.
        """

        if retrieval_top_k <= 0:
            raise ValueError(
                "retrieval_top_k must be greater than zero."
            )

        if rerank_top_k <= 0:
            raise ValueError(
                "rerank_top_k must be greater than zero."
            )

        multi_query_result = (
            self.multi_query_retriever.retrieve(
                query=request.query,
                queries=queries,
                top_k_per_query=retrieval_top_k,
                project_id=request.project_id,
                organization_id=(
                    request.organization_id
                ),
                metadata_filter=(
                    request.metadata_filter
                ),
            )
        )

        candidates = [
            RerankCandidate(
                id=result.id,
                text=result.text,
                retrieval_score=result.score,
                metadata=result.metadata,
            )
            for result in (
                multi_query_result.results
            )
        ]

        reranked_results = (
            self.reranker_engine.rerank(
                RerankQuery(
                    query=request.query,
                    candidates=candidates,
                    top_k=rerank_top_k,
                )
            )
        )

        context = self.context_builder.build(
            reranked_results
        )

        retrieved_ids = [
            result.id
            for result
            in multi_query_result.results
        ]

        retrieved_scores = {
            result.id: result.score
            for result
            in multi_query_result.results
        }

        reranked_ids = [
            result.id
            for result
            in reranked_results
        ]

        reranked_scores = {
            result.id: result.rerank_score
            for result
            in reranked_results
        }

        return RAGResult(
            query=request.query,
            context=context,
            metadata={
                "retrieved_count": (
                    len(
                        multi_query_result.results
                    )
                ),

                "retrieved_ids": (
                    retrieved_ids
                ),

                "retrieved_scores": (
                    retrieved_scores
                ),

                "reranked_count": (
                    len(reranked_results)
                ),

                "reranked_ids": (
                    reranked_ids
                ),

                "reranked_scores": (
                    reranked_scores
                ),

                "source_count": (
                    len(context.sources)
                ),

                "multi_query_count": (
                    len(
                        multi_query_result.queries
                    )
                ),

                "multi_queries": (
                    multi_query_result.queries
                ),
            },
        )