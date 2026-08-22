from app.ai.bootstrap import register_providers
from app.ai.registry import ProviderRegistry
from app.ai.types import ChatRequest, ChatResponse
from app.evaluation.evidence_check_policy import (
    EvidenceCheckPolicy,
)
from app.evaluation.evidence_judge import (
    EvidenceSufficiencyJudge,
)
from app.rag.engine import RAGEngine
from app.rag.prompt_builder import RAGPromptBuilder
from app.rag.schemas import RAGQuery, RAGResult


class RAGGenerationEngine:
    """
    Generates an LLM response using retrieved enterprise context.

    Pipeline:

        retrieval
            ↓
        reranking
            ↓
        evidence-check gate
            ↓
        evidence judge when needed
            ↓
        generation or abstention

    The evidence judge sees the complete reranked
    evidence, while the generation model receives
    the controlled ContextBuilder output.
    """

    ABSTENTION_MESSAGE = (
        "I don't have enough reliable information in "
        "the retrieved context to answer this question."
    )

    def __init__(
        self,
        rag_engine: RAGEngine | None = None,
        evidence_judge: (
            EvidenceSufficiencyJudge | None
        ) = None,
        evidence_check_policy: (
            EvidenceCheckPolicy | None
        ) = None,
    ):
        self.rag_engine = (
            rag_engine
            or RAGEngine()
        )

        self.evidence_judge = (
            evidence_judge
            or EvidenceSufficiencyJudge()
        )

        self.evidence_check_policy = (
            evidence_check_policy
            or EvidenceCheckPolicy()
        )

        if not ProviderRegistry.providers():
            register_providers()

    def _should_check_evidence(
        self,
        rag_result: RAGResult,
    ) -> bool:
        """
        Decide whether the evidence-sufficiency judge
        should be invoked.

        IMPORTANT:
        This is only a cost/latency gate.

        It does NOT decide whether the answer is
        safe to generate.
        """

        confidence = rag_result.metadata.get(
            "confidence",
            {},
        )

        top_score = confidence.get(
            "top_score"
        )

        score_margin = confidence.get(
            "score_margin"
        )

        multi_query = rag_result.metadata.get(
            "multi_query",
            {},
        )

        if (
            self.evidence_check_policy
            .always_check_multi_query
            and multi_query.get(
                "enabled",
                False,
            )
        ):
            return True

        if top_score is None:
            return True

        if (
            top_score
            < self.evidence_check_policy
            .minimum_rerank_score
        ):
            return True

        if (
            score_margin is None
        ):
            return True

        if (
            score_margin
            < self.evidence_check_policy
            .minimum_score_margin
        ):
            return True

        return False

    def _abstain(
        self,
        *,
        rag_result: RAGResult,
        model: str,
        evidence_result,
    ) -> tuple[ChatResponse, RAGResult]:
        """
        Construct a local abstention response without
        calling the generation model.
        """

        rag_result.metadata[
            "abstention"
        ] = {
            "abstained": True,
            "reason": "insufficient_evidence",
            "judge_confidence": (
                evidence_result.confidence
            ),
            "explanation": (
                evidence_result.explanation
            ),
        }

        response = ChatResponse(
            content=self.ABSTENTION_MESSAGE,
            model=model,
            prompt_tokens=0,
            completion_tokens=0,
            total_tokens=0,
            latency=0.0,
            sources=[
                {
                    "id": source.id,
                    "text": source.text,
                    "score": source.score,
                    "metadata": dict(
                        source.metadata,
                    ),
                }
                for source
                in rag_result.context.sources
            ],
        )

        return response, rag_result

    def generate(
        self,
        *,
        request: RAGQuery,
        provider: str,
        model: str,
        temperature: float = 0.7,
    ) -> tuple[ChatResponse, RAGResult]:
        """
        Retrieve, optionally judge evidence, then either
        abstain or generate a grounded response.
        """

        # ------------------------------------------
        # Retrieval + reranking
        # ------------------------------------------

        rag_result = (
            self.rag_engine.retrieve_context(
                request,
            )
        )

        # ------------------------------------------
        # Evidence-check gate
        # ------------------------------------------

        should_check = (
            self._should_check_evidence(
                rag_result,
            )
        )

        rag_result.metadata[
            "evidence_check"
        ] = {
            "checked": should_check,
            "minimum_rerank_score": (
                self.evidence_check_policy
                .minimum_rerank_score
            ),
            "minimum_score_margin": (
                self.evidence_check_policy
                .minimum_score_margin
            ),
        }

        # ------------------------------------------
        # Strong evidence:
        # skip judge and generate
        # ------------------------------------------

        if not should_check:

            rag_result.metadata[
                "evidence_sufficiency"
            ] = {
                "checked": False,
                "sufficient": None,
                "reason": (
                    "evidence_check_not_required"
                ),
            }

            rag_result.metadata[
                "abstention"
            ] = {
                "abstained": False,
            }

            return self._generate_response(
                request=request,
                model=model,
                temperature=temperature,
                provider=provider,
                rag_result=rag_result,
            )

        # ------------------------------------------
        # Build COMPLETE reranked evidence
        # ------------------------------------------

        evidence = (
            rag_result.metadata.get(
                "reranked_evidence",
                [],
            )
        )

        evidence_sections = [
            (
                f"[Source {index + 1}]\n"
                f"{item['text']}"
            )
            for index, item
            in enumerate(evidence)
        ]

        full_evidence = "\n\n".join(
            evidence_sections
        )

        # ------------------------------------------
        # Evidence sufficiency judge
        # ------------------------------------------

        evidence_result = (
            self.evidence_judge.evaluate(
                question=request.query,
                context=full_evidence,
                provider=provider,
                model=model,
            )
        )

        rag_result.metadata[
            "evidence_sufficiency"
        ] = {
            "checked": True,
            "sufficient": (
                evidence_result.sufficient
            ),
            "confidence": (
                evidence_result.confidence
            ),
            "explanation": (
                evidence_result.explanation
            ),
        }

        # ------------------------------------------
        # Abstain
        # ------------------------------------------

        if not evidence_result.sufficient:

            return self._abstain(
                rag_result=rag_result,
                model=model,
                evidence_result=evidence_result,
            )

        # ------------------------------------------
        # Generate
        # ------------------------------------------

        rag_result.metadata[
            "abstention"
        ] = {
            "abstained": False,
        }

        return self._generate_response(
            request=request,
            model=model,
            temperature=temperature,
            provider=provider,
            rag_result=rag_result,
        )

    def _generate_response(
        self,
        *,
        request: RAGQuery,
        model: str,
        temperature: float,
        provider: str,
        rag_result: RAGResult,
    ) -> tuple[ChatResponse, RAGResult]:
        """
        Generate the grounded LLM response using the
        final controlled context.
        """

        messages = RAGPromptBuilder.build(
            query=request.query,
            context=rag_result.context,
        )

        chat_request = ChatRequest(
            messages=messages,
            model=model,
            temperature=temperature,
        )

        llm_provider = ProviderRegistry.get(
            provider,
        )

        response = llm_provider.generate(
            chat_request,
        )

        return response, rag_result