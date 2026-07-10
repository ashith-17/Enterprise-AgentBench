from openai import OpenAI

from app.core.config import settings


class LLMService:
    """
    Wrapper around an OpenAI-compatible API.
    Works with OpenAI, OpenRouter, Groq, Together, etc.
    """

    def __init__(self):
        self.client = OpenAI(
            api_key=settings.OPENAI_API_KEY,
            base_url=settings.OPENAI_BASE_URL,
        )

    def generate(
        self,
        *,
        system_prompt: str,
        user_message: str,
        model: str,
        temperature: float = 0.7,
    ) -> str:

        response = self.client.chat.completions.create(
            model=model,
            temperature=temperature,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt,
                },
                {
                    "role": "user",
                    "content": user_message,
                },
            ],
        )

        return response.choices[0].message.content