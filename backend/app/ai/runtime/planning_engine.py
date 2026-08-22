from app.ai.prompts.planner_prompt_builder import (
    PlannerPromptBuilder,
)
from app.ai.registry import ProviderRegistry
from app.ai.runtime.agent_action import AgentAction
from app.ai.runtime.agent_state import AgentState
from app.ai.runtime.observation_formatter import (
    ObservationFormatter,
)
from app.ai.tools.planner import ToolPlanner
from app.ai.types import ChatRequest


class PlanningEngine:
    """
    Decides the next action for the agent.
    """

    @staticmethod
    def plan(
        *,
        provider: str,
        model: str,
        temperature: float,
        state: AgentState,
        tools_enabled: bool,
    ) -> AgentAction:

        llm = ProviderRegistry.get(
            provider,
        )

        planner_messages = [
            {
                "role": "system",
                "content": PlannerPromptBuilder.build(
                    tools_enabled=tools_enabled,
                ),
            }
        ]

        # ------------------------------------------
        # Conversation History
        # ------------------------------------------

        for message in state.messages:

            planner_messages.append(
                {
                    "role": message.role,
                    "content": message.content,
                }
            )

        # ------------------------------------------
        # Tool Observations
        # ------------------------------------------

        planner_messages.extend(
            ObservationFormatter.format(
                state.observations,
            )
        )

        # ------------------------------------------
        # Build planner request
        # ------------------------------------------

        request = ChatRequest(
            model=model,
            temperature=temperature,
            messages=planner_messages,
        )

        response = llm.generate(
            request,
        )

        # ------------------------------------------
        # No tools allowed
        # ------------------------------------------

        if not tools_enabled:
            return AgentAction(
                action="respond",
            )

        # ------------------------------------------
        # Planner finished
        # ------------------------------------------

        if response.content.strip() == "NONE":
            return AgentAction(
                action="respond",
            )

        tool = ToolPlanner.parse(
            response.content,
        )

        if tool is None:
            return AgentAction(
                action="respond",
            )

        tool_name = tool.pop(
            "tool",
        )

        return AgentAction(
            action="tool",
            tool=tool_name,
            arguments=tool,
        )