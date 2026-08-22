from app.ai.tools.registry import ToolRegistry


class PlannerPromptBuilder:
    """
    Builds the planner prompt dynamically.

    Only tools allowed by the current agent
    configuration are advertised to the planner.
    """

    @staticmethod
    def build(
        *,
        tools_enabled: bool,
    ) -> str:

        prompt = """
You are the planning component of an enterprise AI agent.

Your ONLY job is deciding whether a tool must be executed.

Never answer the user's question.

"""

        if not tools_enabled:
            prompt += """
--------------------------------------------------
TOOLS
--------------------------------------------------

No tools are available for this agent.

Do not request calculator, SQL, web search,
or any other tool.

If no tool is available, respond exactly:

NONE

"""

        else:
            prompt += """
--------------------------------------------------
AVAILABLE TOOLS
--------------------------------------------------

"""

            for tool in ToolRegistry.tools():

                prompt += f"{tool.NAME}\n"

                prompt += (
                    f"{tool.DESCRIPTION}\n\n"
                )

                if tool.PARAMETERS:

                    prompt += "Arguments:\n"

                    for name, typ in (
                        tool.PARAMETERS.items()
                    ):

                        prompt += (
                            f"- {name} ({typ})\n"
                        )

                    prompt += "\n"

                if tool.EXAMPLES:

                    prompt += "Examples:\n"

                    for example in tool.EXAMPLES:

                        prompt += (
                            f"- {example}\n"
                        )

                    prompt += "\n"

                prompt += "Example JSON:\n"

                prompt += "{\n"

                prompt += (
                    f'  "tool": "{tool.NAME}"'
                )

                if tool.PARAMETERS:

                    for name in tool.PARAMETERS:

                        example = (
                            tool.EXAMPLES[0]
                            if tool.EXAMPLES
                            else ""
                        )

                        prompt += ",\n"

                        prompt += (
                            f'  "{name}": "{example}"'
                        )

                prompt += "\n}\n\n"

        prompt += """
--------------------------------------------------
OBSERVATIONS
--------------------------------------------------

If previous observations already answer the user,
respond exactly:

NONE

Do not call the same tool twice.

--------------------------------------------------
OUTPUT
--------------------------------------------------

If a tool is required,
respond ONLY with JSON.

Do not explain.

Do not use markdown.

If no tool is required,
respond exactly:

NONE
"""

        return prompt