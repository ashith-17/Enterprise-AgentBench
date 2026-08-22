from app.context.schemas import (
    RetrievedContext,
)


class RAGPromptBuilder:
    """
    Builds a grounded prompt from retrieved context.
    """

    SYSTEM_INSTRUCTIONS = """
You are an enterprise AI assistant.

Answer the user's question using the provided context.

Rules:
- Use the retrieved context as your primary source of truth.
- Do not invent facts that are not supported by the context.
- If the context does not contain enough information, say so.
- Keep the answer clear and concise.
- Cite retrieved sources using [Source N] when making claims derived from them.
""".strip()

    @classmethod
    def build(
        cls,
        query: str,
        context: RetrievedContext,
    ) -> list[dict]:
        """
        Build normalized chat messages for the LLM.
        """

        context_text = context.text.strip()

        if not context_text:
            context_text = (
                "[No relevant context was retrieved.]"
            )

        user_content = (
            "CONTEXT:\n"
            f"{context_text}\n\n"
            "USER QUESTION:\n"
            f"{query}"
        )

        return [
            {
                "role": "system",
                "content": cls.SYSTEM_INSTRUCTIONS,
            },
            {
                "role": "user",
                "content": user_content,
            },
        ]