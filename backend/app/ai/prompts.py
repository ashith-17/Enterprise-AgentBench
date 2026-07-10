from app.database.models.message import Message


class PromptBuilder:
    """
    Builds prompts for the LLM.
    """

    def build(
        self,
        *,
        system_prompt: str,
        history: list[Message],
        user_message: str,
    ) -> list[dict]:

        messages = [
            {
                "role": "system",
                "content": system_prompt,
            }
        ]

        for message in history:
            messages.append(
                {
                    "role": message.role,
                    "content": message.content,
                }
            )

        messages.append(
            {
                "role": "user",
                "content": user_message,
            }
        )

        return messages