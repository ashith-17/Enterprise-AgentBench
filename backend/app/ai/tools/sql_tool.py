import json
import time

from app.ai.tools.base_tool import BaseTool
from app.ai.tools.sql_executor import SQLExecutor
from app.ai.tools.sql_planner import SQLPlanner
from app.ai.tools.sql_schema_loader import SQLSchemaLoader
from app.ai.tools.sql_validator import SQLValidator
from app.ai.tools.tool_context import ToolContext
from app.ai.tools.tool_result import ToolResult


class SQLTool(BaseTool):
    """
    Natural language SQL tool.
    """

    NAME = "sql"

    DESCRIPTION = (
        "Queries the PostgreSQL database "
        "using natural language."
    )

    PARAMETERS = {
        "question": "string",
    }

    EXAMPLES = [
        "Show all users",
        "Count conversations",
        "List recent messages",
        "Show active agents",
    ]

    def execute(
        self,
        *,
        question: str,
    ) -> ToolResult:
        """
        Execute a natural language SQL query.
        """

        start = time.perf_counter()

        # ------------------------------------------
        # Load schema
        # ------------------------------------------

        schema = SQLSchemaLoader.load(
            self.context.db,
        )

        # ------------------------------------------
        # Generate SQL
        # ------------------------------------------

        sql = SQLPlanner.generate_sql(
            provider=self.context.provider,
            model=self.context.model,
            temperature=0,
            schema=schema,
            question=question,
        )

        # ------------------------------------------
        # Validate SQL
        # ------------------------------------------

        SQLValidator.validate(sql)

        # ------------------------------------------
        # Execute SQL
        # ------------------------------------------

        rows = SQLExecutor.execute(
            db=self.context.db,
            sql=sql,
        )

        elapsed_ms = round(
            (time.perf_counter() - start) * 1000,
            2,
        )

        # ------------------------------------------
        # Return result
        # ------------------------------------------

        return ToolResult(
            success=True,
            output=json.dumps(
                rows,
                indent=2,
                default=str,
            ),
            metadata={
                "question": question,
                "sql": sql,
                "row_count": len(rows),
                "execution_ms": elapsed_ms,
            },
        )