from app.ai.registry import ProviderRegistry
from app.ai.types import ChatRequest


class SQLPlanner:
    """
    Converts natural language into SQL.
    """

    @staticmethod
    def generate_sql(
        *,
        provider: str,
        model: str,
        temperature: float,
        schema: str,
        question: str,
    ) -> str:
        """
        Generate a safe PostgreSQL SELECT query.
        """

        llm = ProviderRegistry.get(
            provider,
        )

        prompt = f"""
You are an expert PostgreSQL query generator.

Your task is to generate EXACTLY ONE PostgreSQL SELECT statement.

==================================================
DATABASE SCHEMA
==================================================

{schema}

==================================================
USER REQUEST
==================================================

{question}

==================================================
RULES
==================================================

1. Output ONLY SQL.
2. Do NOT use markdown.
3. Do NOT explain anything.
4. Generate exactly one statement.
5. Only SELECT queries are allowed.
6. Never generate:
   - INSERT
   - UPDATE
   - DELETE
   - DROP
   - ALTER
   - CREATE
   - TRUNCATE
   - GRANT
   - REVOKE
7. Never invent tables.
8. Never invent columns.
9. Use only tables and columns from the schema.
10. Prefer COUNT(*) for counting questions.
11. Prefer explicit column names instead of SELECT * whenever possible.
12. If the user asks to list records and no limit is specified, append:
    LIMIT 100
13. Return SQL only.
"""

        request = ChatRequest(
            model=model,
            temperature=temperature,
            messages=[
                {
                    "role": "system",
                    "content": prompt,
                }
            ],
        )

        response = llm.generate(
            request,
        )

        return response.content.strip()