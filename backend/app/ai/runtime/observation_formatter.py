from app.ai.runtime.observation import Observation


class ObservationFormatter:
    """
    Converts tool observations into LLM messages.
    """

    @staticmethod
    def format(
        observations: list[Observation],
    ) -> list[dict]:

        messages = []

        for observation in observations:

            messages.append(
                {
                    "role": "system",
                    "content": (
                        f"Observation\n"
                        f"Tool: {observation.tool}\n"
                        f"Output: {observation.output}"
                    ),
                }
            )

        return messages