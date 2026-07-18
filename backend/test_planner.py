from app.ai.tools.planner import ToolPlanner

result = ToolPlanner.parse(
    '{"tool":"calculator","expression":"2+2"}'
)

print(result)