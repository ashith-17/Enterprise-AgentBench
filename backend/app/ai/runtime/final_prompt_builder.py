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

Do NOT call tools.

Do NOT generate SQL.

Do NOT explain your reasoning.

Respond in clear, natural language.

If an observation contains the answer, use it directly.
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
        # Tool Observations
        # ------------------------------------------

        prompt.extend(
            ObservationFormatter.format(
                state.observations,
            )
        )

        return prompt