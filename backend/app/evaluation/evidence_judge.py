import json
import re
from dataclasses import dataclass

from app.ai.bootstrap import register_providers
from app.ai.registry import ProviderRegistry
from app.ai.types import ChatRequest


@dataclass
class EvidenceSufficiencyResult:
    """
    Determines whether the retrieved context contains
    enough evidence to answer the question.
    """

    sufficient: bool

    confidence: float

    explanation: str


class EvidenceSufficiencyJudge:
    """
    Uses an LLM to determine whether retrieved evidence
    is sufficient to answer a question.

    This judge does NOT generate an answer.

    It only decides:

        sufficient = True
            -> retrieved evidence is enough

        sufficient = False
            -> system should abstain
    """

    def __init__(self):
        if not ProviderRegistry.providers():
            register_providers()

    def evaluate(
        self,
        *,
        question: str,
        context: str,
        provider: str,
        model: str,
    ) -> EvidenceSufficiencyResult:
        """
        Evaluate whether the supplied context contains
        enough information to answer the question.
        """

        prompt = f"""
You are an evidence-sufficiency judge for an
enterprise RAG system.

Your ONLY task is to determine whether the supplied
retrieved context contains enough evidence to answer
the user's question.

Do not answer the question yourself.

Do not use outside knowledge.

Definitions:

1. sufficient:
   true =
   The retrieved context contains enough relevant evidence
   to answer the user's question reliably.

   false =
   The context is missing required information, is
   irrelevant, is too ambiguous, or does not provide
   enough evidence for a grounded answer.

2. confidence:
   How confident are you that the sufficient decision
   is correct?

   0.0 = very uncertain
   1.0 = very certain

Important rules:

- If the question asks for information that does not
  appear in the context, return false.
- Do not use outside knowledge.
- Do not invent facts.
- Do not rely on facts that are only implied by general
  world knowledge.
- For multi-part questions, every required part must be
  supported by the retrieved context.
- For comparison questions, all required sides of the
  comparison must be supported.
- Evidence may be distributed across multiple sources.
- Multiple sources may collectively provide sufficient
  evidence even when no single source contains the
  complete answer.
- The sources do NOT need to state the final conclusion
  verbatim in one sentence.
- If the conclusion follows from directly stated facts
  in the retrieved sources through straightforward
  synthesis, the evidence may be considered sufficient.
- Straightforward synthesis means combining explicit facts
  that are directly relevant to the question.
- Do not perform speculative, creative, or multi-step
  inference.
- Do not require identical wording between the question
  and the evidence; semantically equivalent evidence is
  acceptable.
- Do not reject evidence merely because the final
  relationship is not explicitly stated in one source.
- Be conservative when required evidence is genuinely
  missing or ambiguous.
- Judge whether the context can answer the question at the
  level of specificity required by the question and its
  meaning.
- A question asking for a plan's price is answerable when
  the context explicitly states that the plan has custom
  pricing, even if no numeric price is given.
- Do not assume that a question always requires a numeric
  value merely because it uses words such as "price", "cost",
  or "rate".
- When evaluating whether evidence is sufficient, answerability
  depends on whether the context supports the intended answer,
  not whether it provides the maximum possible numerical
  specificity.

- For example, if the question asks "What is Nimbus's
  Enterprise plan price?" and the context states "Custom
  pricing", the evidence is sufficient because "Custom pricing"
  is the supported answer to the pricing question.

- Treat an explicitly stated pricing model such as "custom
  pricing", "contact sales", "usage-based pricing", or
  "negotiated pricing" as a valid pricing answer unless the
  question explicitly asks for an exact numeric amount.

Examples of acceptable synthesis:

Example 1:
Source A says API requests use Bearer tokens.
Source B says the Auth Service issues JWTs.
A question asking how API authentication relates to the
Auth Service may be answerable by combining those explicit
facts.

Example 2:
Source A states a plan has a 99.9% uptime commitment.
Source B states the same plan has a specific rate limit.
A question asking about that plan's limits and reliability
may be answerable by combining the two facts.

Return ONLY valid JSON in exactly this format:

{{
  "sufficient": true,
  "confidence": 0.0,
  "explanation": "brief explanation"
}}

QUESTION:
{question}

RETRIEVED CONTEXT:
{context}
""".strip()

        request = ChatRequest(
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a strict evidence sufficiency "
                        "judge. Return only JSON."
                    ),
                },
                {
                    "role": "user",
                    "content": prompt,
                },
            ],
            model=model,
            temperature=0.0,
        )

        llm = ProviderRegistry.get(
            provider,
        )

        response = llm.generate(
            request,
        )

        data = self._parse_json(
            response.content,
        )

        sufficient = self._normalize_boolean(
            data.get(
                "sufficient",
                False,
            )
        )

        confidence = self._normalize_score(
            data.get(
                "confidence",
                0.0,
            )
        )

        return EvidenceSufficiencyResult(
            sufficient=sufficient,
            confidence=confidence,
            explanation=str(
                data.get(
                    "explanation",
                    "",
                )
            ),
        )

    @staticmethod
    def _normalize_boolean(
        value: object,
    ) -> bool:
        """
        Normalize common boolean-like outputs.
        """

        if isinstance(
            value,
            bool,
        ):
            return value

        if isinstance(
            value,
            str,
        ):
            normalized = (
                value.strip().lower()
            )

            if normalized in {
                "true",
                "yes",
                "1",
            }:
                return True

            if normalized in {
                "false",
                "no",
                "0",
            }:
                return False

        if isinstance(
            value,
            (int, float),
        ):
            return bool(value)

        return False

    @staticmethod
    def _normalize_score(
        value: object,
    ) -> float:
        """
        Convert judge confidence into [0, 1].
        """

        try:
            score = float(value)
        except (
            TypeError,
            ValueError,
        ):
            return 0.0

        return max(
            0.0,
            min(
                1.0,
                score,
            ),
        )

    @staticmethod
    def _parse_json(
        content: str,
    ) -> dict:
        """
        Parse JSON even when the model wraps it
        in a markdown code fence or surrounding text.
        """

        content = content.strip()

        # ------------------------------------------
        # Direct JSON
        # ------------------------------------------

        try:
            value = json.loads(
                content,
            )

            if isinstance(
                value,
                dict,
            ):
                return value

        except json.JSONDecodeError:
            pass

        # ------------------------------------------
        # Markdown code fence
        # ------------------------------------------

        fenced = re.search(
            r"```(?:json)?\s*(\{.*?\})\s*```",
            content,
            flags=re.DOTALL,
        )

        if fenced:
            try:
                value = json.loads(
                    fenced.group(1),
                )

                if isinstance(
                    value,
                    dict,
                ):
                    return value

            except json.JSONDecodeError:
                pass

        # ------------------------------------------
        # First JSON object
        # ------------------------------------------

        start = content.find("{")
        end = content.rfind("}")

        if (
            start != -1
            and end != -1
            and start < end
        ):
            try:
                value = json.loads(
                    content[
                        start : end + 1
                    ],
                )

                if isinstance(
                    value,
                    dict,
                ):
                    return value

            except json.JSONDecodeError:
                pass

        raise ValueError(
            "Evidence sufficiency judge "
            "returned invalid JSON."
        )