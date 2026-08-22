from app.ai.runtime.agent_state import AgentState
from app.ai.runtime.observation import Observation
from app.ai.runtime.planning_engine import PlanningEngine
from app.ai.tools.executor import ToolExecutor
from app.ai.tools.tool_context import ToolContext


class AgentLoop:
    """
    Executes the reasoning loop for an AI agent.
    """

    @classmethod
    def run(
        cls,
        *,
        state: AgentState,
        context: ToolContext,
        provider: str,
        model: str,
        temperature: float,
    ) -> AgentState:

        while state.step < state.max_steps:

            state.step += 1

            # ------------------------------------------
            # Ask planner
            # ------------------------------------------

            action = PlanningEngine.plan(
                provider=provider,
                model=model,
                temperature=0,
                state=state,
                tools_enabled=context.tools_enabled,
            )

            # ------------------------------------------
            # Planner is finished
            # ------------------------------------------

            if action.action == "respond":
                break

            # ------------------------------------------
            # Defense-in-depth
            #
            # Never execute a tool when the agent
            # configuration has disabled tools.
            # ------------------------------------------

            if not context.tools_enabled:
                break

            # ------------------------------------------
            # Execute Tool
            # ------------------------------------------

            result = ToolExecutor.execute(
                action.tool,
                context=context,
                **action.arguments,
            )

            # ------------------------------------------
            # Store Observation
            # ------------------------------------------

            state.observations.append(
                Observation(
                    tool=action.tool,
                    output=result.output,
                )
            )

            # ------------------------------------------
            # Current runtime intentionally stops after
            # one tool execution.
            # ------------------------------------------

            break

        return state