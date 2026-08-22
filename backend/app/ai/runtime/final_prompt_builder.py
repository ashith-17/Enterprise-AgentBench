from app.ai.runtime.agent_state import AgentState
from app.ai.runtime.observation_formatter import (
    ObservationFormatter,
)


class FinalPromptBuilder:
    """
    Builds the final prompt sent to the LLM.
    """

    @staticmethod
    def build(
        state: AgentState,
    ) -> list[dict]:

        prompt = [
            {
                "role": "system",
                "content": """
You are an enterprise AI assistant.

Answer the user's most recent question.

If tool observations are available, use them as facts.

If retrieved enterprise context is available, use it as the
primary source of truth for claims related to the user's question.

Do NOT call tools.

Do NOT generate SQL.

Do NOT explain your reasoning.

Respond in clear, natural language.

If an observation or retrieved context contains the answer,
use it directly.

When making claims based on retrieved context, cite the
corresponding source using [Source N].
""".strip(),
            }
        ]

        # ------------------------------------------
        # Conversation History
        # ------------------------------------------

        for message in state.messages:

            prompt.append(
                {
                    "role": message.role,
                    "content": message.content,
                }
            )

        # ------------------------------------------
        # Retrieved RAG Context
        # ------------------------------------------

        if (
            state.rag_context is not None
            and state.rag_context.text.strip()
        ):
            prompt.append(
                {
                    "role": "system",
                    "content": (
                        "RETRIEVED ENTERPRISE CONTEXT:\n\n"
                        f"{state.rag_context.text}"
                    ),
                }
            )

        # ------------------------------------------
        # Tool Observations
        # ------------------------------------------

        prompt.extend(
            ObservationFormatter.format(
                state.observations,
            )
        )

        return prompt