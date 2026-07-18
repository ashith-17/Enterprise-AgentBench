from app.database.models.agent_config import AgentConfig
from app.database.models.message import Message


class PromptBuilder:
    """
    Builds prompts for LLM providers.
    """

    @staticmethod
    def build(
        *,
        config: AgentConfig,
        messages: list[Message],
    ) -> list[dict[str, str]]:
        """
        Build a provider-agnostic chat prompt.
        """

        prompt: list[dict[str, str]] = [
            {
                "role": "system",
                "content": config.system_prompt,
            }
        ]

        for message in messages:
            prompt.append(
                {
                    "role": message.role,
                    "content": message.content,
                }
            )

        return prompt