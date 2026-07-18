from app.ai.tools.registry import ToolRegistry
from app.ai.tools.tool_context import ToolContext


class ToolExecutor:
    """
    Executes registered tools.
    """

    @staticmethod
    def execute(
        tool_name: str,
        context: ToolContext,
        **kwargs,
    ):
        """
        Execute a tool.
        """

        tool = ToolRegistry.create(
            tool_name,
            context,
        )

        return tool.execute(
            **kwargs,
        )