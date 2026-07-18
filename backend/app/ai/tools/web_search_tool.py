import json

from app.ai.tools.base_tool import BaseTool
from app.ai.tools.tool_result import ToolResult
from app.ai.tools.web_search_provider import (
    WebSearchProvider,
)


class WebSearchTool(BaseTool):
    """
    Searches the web using Tavily.
    """

    NAME = "web_search"

    DESCRIPTION = (
        "Searches the web for recent information."
    )

    PARAMETERS = {
        "query": "string",
    }

    EXAMPLES = [
        "Latest OpenAI news",
        "Who won yesterday's IPL match?",
        "Current weather in Bangalore",
        "Latest NVIDIA GPU",
    ]

    def execute(
        self,
        *,
        query: str,
    ) -> ToolResult:
        """
        Search the web.
        """

        results = WebSearchProvider.search(
            query=query,
        )

        return ToolResult(
            success=True,
            output=json.dumps(
                results,
                indent=2,
            ),
            metadata={
                "query": query,
                "results": len(results),
            },
        )