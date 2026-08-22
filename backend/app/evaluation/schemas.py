from dataclasses import dataclass
from dataclasses import field


@dataclass
class EvaluationSample:
    """
    One benchmark question and its expected result.
    """

    id: str

    question: str

    relevant_document_ids: set[str] = field(
        default_factory=set,
    )

    relevant_chunk_ids: set[str] = field(
        default_factory=set,
    )

    hard_negative_chunk_ids: set[str] = field(
        default_factory=set,
    )

    reference_answer: str | None = None

    project_id: int | None = None

    organization_id: int | None = None

    is_answerable: bool = True

    metadata: dict = field(
        default_factory=dict,
    )


@dataclass
class RetrievalEvaluationResult:
    """
    Retrieval quality metrics for one sample.
    """

    sample_id: str

    retrieved_ids: list[str]

    relevant_ids: set[str]

    recall_at_k: float

    precision_at_k: float

    reciprocal_rank: float

    ndcg_at_k: float

    k: int

    # ------------------------------------------
    # Unanswerable evaluation
    # ------------------------------------------

    unanswerable_correct: bool = True

    # ------------------------------------------
    # Hard-negative evaluation
    # ------------------------------------------

    hard_negative_ids: set[str] = field(
        default_factory=set,
    )

    hard_negative_scores: dict[str, float] = field(
        default_factory=dict,
    )

    relevant_scores: dict[str, float] = field(
        default_factory=dict,
    )

    hard_negative_separation: float | None = None

    relevant_above_hard_negative: bool | None = None

    # ------------------------------------------
    # Score / margin analysis
    # ------------------------------------------

    top_score: float | None = None

    second_score: float | None = None

    score_margin: float | None = None

    

@dataclass
class GenerationEvaluationResult:
    """
    Generation quality metrics for one sample.
    """

    sample_id: str

    answer: str

    reference_answer: str | None

    # ------------------------------------------
    # Lexical metrics
    # ------------------------------------------

    relevance_score: float | None = None

    context_coverage_score: float = 0.0

    # ------------------------------------------
    # Citation metrics
    # ------------------------------------------

    citation_count: int = 0

    citation_grounded: bool = True

    # ------------------------------------------
    # Semantic LLM-judge metrics
    # ------------------------------------------

    semantic_relevance_score: float | None = None

    faithfulness_score: float | None = None

    groundedness_score: float | None = None

    judge_explanation: str = ""

    # ------------------------------------------
    # Answerability / abstention
    # ------------------------------------------
    abstention_detected: bool = False

    abstention_correct: bool = True
    

    # ------------------------------------------
    # Additional metadata
    # ------------------------------------------

    metadata: dict = field(
        default_factory=dict,
    )


@dataclass
class EvaluationReport:
    """
    Aggregated benchmark results.
    """

    dataset_name: str

    sample_count: int

    retrieval_results: list[
        RetrievalEvaluationResult
    ] = field(
        default_factory=list,
    )

    generation_results: list[
        GenerationEvaluationResult
    ] = field(
        default_factory=list,
    )

    metadata: dict = field(
        default_factory=dict,
    )