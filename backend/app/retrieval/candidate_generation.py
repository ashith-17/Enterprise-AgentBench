from app.retrieval.dense_retriever import (
    DenseRetriever,
)
from app.retrieval.engine import (
    RetrievalEngine,
)
from app.retrieval.multi_query_retriever import (
    MultiQueryRetriever,
)
from app.retrieval.query_complexity import (
    QueryComplexityAnalyzer,
)
from app.retrieval.schemas import (
    RetrievalQuery,
    RetrievalResult,
)


class CandidateGenerationEngine:
    """
    Produces a dense candidate pool using either
    single-query or selective multi-query retrieval.
    """

    def __init__(
        self,
        dense_retriever: RetrievalEngine | None = None,
        multi_query_retriever: (
            MultiQueryRetriever | None
        ) = None,
        complexity_analyzer: (
            QueryComplexityAnalyzer | None
        ) = None,
    ):
        self.dense_retriever = (
            dense_retriever
            or RetrievalEngine(
                retriever="dense",
            )
        )

        dense_impl = (
            self.dense_retriever.retriever
        )

        if multi_query_retriever is not None:
            self.multi_query_retriever = (
                multi_query_retriever
            )
        elif isinstance(
            dense_impl,
            DenseRetriever,
        ):
            self.multi_query_retriever = (
                MultiQueryRetriever(
                    dense_retriever=dense_impl,
                )
            )
        else:
            self.multi_query_retriever = (
                MultiQueryRetriever()
            )

        self.complexity_analyzer = (
            complexity_analyzer
            or QueryComplexityAnalyzer()
        )

    def retrieve(
        self,
        query: RetrievalQuery,
        *,
        query_variants: list[str] | None = None,
        use_multi_query: bool = False,
        per_query_top_k: int = 5,
    ) -> list[RetrievalResult]:

        # ------------------------------------------
        # Explicit multi-query request
        # ------------------------------------------

        if use_multi_query:
            return self.multi_query_retriever.retrieve(
                query,
                query_variants=query_variants,
                per_query_top_k=per_query_top_k,
            )

        # ------------------------------------------
        # Analyze query complexity
        # ------------------------------------------

        complexity = (
            self.complexity_analyzer.analyze(
                query.query,
            )
        )

        # ------------------------------------------
        # Automatic selective multi-query
        #
        # We only activate it when BOTH:
        #
        # 1. The query looks structurally complex
        # 2. Query variants are available
        # ------------------------------------------

        if (
            complexity.trigger_multi_query
            and query_variants
        ):
            return self.multi_query_retriever.retrieve(
                query,
                query_variants=query_variants,
                per_query_top_k=per_query_top_k,
            )

        # ------------------------------------------
        # Normal single-query retrieval
        # ------------------------------------------

        return self.dense_retriever.retrieve(
            query,
        )