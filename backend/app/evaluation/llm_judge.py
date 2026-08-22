import json
import re
from dataclasses import dataclass

from app.ai.bootstrap import register_providers
from app.ai.registry import ProviderRegistry
from app.ai.types import ChatRequest


@dataclass
class LLMJudgeResult:
    """
    Semantic evaluation produced by an LLM judge.
    """

    answer_relevance: float

    faithfulness: float

    groundedness: float

    explanation: str


class LLMJudge:
    """
    Uses an LLM provider to evaluate a generated answer
    against the question and retrieved context.
    """

    def __init__(self):
        if not ProviderRegistry.providers():
            register_providers()

    def evaluate(
        self,
        *,
        question: str,
        answer: str,
        context: str,
        provider: str,
        model: str,
    ) -> LLMJudgeResult:
        """
        Evaluate answer relevance, faithfulness,
        and groundedness.

        Scores are normalized to [0, 1].
        """

        prompt = f"""
You are an evaluation judge for an enterprise RAG system.

Evaluate the generated answer using ONLY the supplied
question, answer, and retrieved context.

Definitions:

1. answer_relevance:
   How directly and correctly does the answer address
   the user's question?
   0.0 = completely irrelevant
   1.0 = directly answers the question

2. faithfulness:
   Are the factual claims in the answer supported by
   the retrieved context?
   0.0 = unsupported or contradicted
   1.0 = fully supported

3. groundedness:
   Is the answer grounded in the supplied context rather
   than invented from outside knowledge?
   0.0 = mostly unsupported
   1.0 = fully grounded

Do not reward style.
Do not use outside knowledge.
Judge only the supplied evidence.

Return ONLY valid JSON in exactly this format:

{{
  "answer_relevance": 0.0,
  "faithfulness": 0.0,
  "groundedness": 0.0,
  "explanation": "brief explanation"
}}

QUESTION:
{question}

RETRIEVED CONTEXT:
{context}

GENERATED ANSWER:
{answer}
""".strip()

        request = ChatRequest(
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a strict RAG evaluation judge. "
                        "Return only JSON."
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

        return LLMJudgeResult(
            answer_relevance=self._normalize_score(
                data.get(
                    "answer_relevance",
                    0.0,
                )
            ),
            faithfulness=self._normalize_score(
                data.get(
                    "faithfulness",
                    0.0,
                )
            ),
            groundedness=self._normalize_score(
                data.get(
                    "groundedness",
                    0.0,
                )
            ),
            explanation=str(
                data.get(
                    "explanation",
                    "",
                )
            ),
        )

    @staticmethod
    def _normalize_score(
        value: object,
    ) -> float:
        """
        Convert judge output into [0, 1].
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
            "LLM judge returned invalid JSON."
        )