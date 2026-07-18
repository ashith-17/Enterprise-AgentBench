from app.ai.tools.base_tool import BaseTool
from app.ai.tools.tool_context import ToolContext


class ToolRegistry:
    """
    Registry for AI tool classes.
    """

    _tools: dict[str, type[BaseTool]] = {}

    @classmethod
    def register(
        cls,
        tool_class: type[BaseTool],
        tool_name: str,
    ) -> None:
        """
        Register a tool class.
        """

        cls._tools[tool_name] = tool_class

    @classmethod
    def create(
        cls,
        name: str,
        context: ToolContext,
    ) -> BaseTool:
        """
        Create a tool instance.
        """

        if name not in cls._tools:
            raise ValueError(
                f"Tool '{name}' not registered."
            )

        tool_class = cls._tools[name]

        return tool_class(
            context,
        )

    @classmethod
    def list_names(
        cls,
    ) -> list[str]:
        """
        Return registered tool names.
        """

        return list(cls._tools.keys())

    @classmethod
    def tools(
        cls,
    ) -> list[type[BaseTool]]:
        """
        Return registered tool classes.
        """

        return list(
            cls._tools.values()
        )

    @classmethod
    def clear(
        cls,
    ) -> None:
        """
        Clear all registered tools.
        """

        cls._tools.clear()