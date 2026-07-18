import json


class ToolPlanner:
    """
    Parses an LLM tool decision.
    """

    @staticmethod
    def parse(
        response: str,
    ) -> dict | None:
        """
        Parse JSON returned by the LLM.
        """

        try:
            return json.loads(response)
        except Exception:
            return None