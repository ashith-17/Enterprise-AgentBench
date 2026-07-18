from app.ai.tools.base_tool import BaseTool
from app.ai.tools.tool_result import ToolResult


class CalculatorTool(BaseTool):
    """
    Calculator tool.
    """

    NAME = "calculator"

    DESCRIPTION = "Evaluates mathematical expressions."

    EXAMPLES = [
        "527*983",
        "(18+5)/2",
        "sqrt(64)",
    ]

    PARAMETERS = {
        "expression": "string",
    }

    def execute(
        self,
        *,
        expression: str,
    ) -> ToolResult:

        result = eval(
            expression,
            {
                "__builtins__": {},
            },
            {},
        )

        return ToolResult(
            success=True,
            output=str(result),
        )