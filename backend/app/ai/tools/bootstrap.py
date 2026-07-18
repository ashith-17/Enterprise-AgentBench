from app.ai.tools.calculator_tool import CalculatorTool
from app.ai.tools.registry import ToolRegistry
from app.ai.tools.sql_tool import SQLTool
from app.ai.tools.web_search_tool import WebSearchTool


def register_tools() -> None:
    """
    Register all available tools.
    """

    ToolRegistry.register(
        CalculatorTool,
        "calculator",
    )

    ToolRegistry.register(
        SQLTool,
        "sql",
    )

    ToolRegistry.register(
        WebSearchTool,
        "web_search",
    )