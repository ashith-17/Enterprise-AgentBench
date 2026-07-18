from app.ai.bootstrap import register_providers
from app.ai.runtime.planning_engine import PlanningEngine

register_providers()

decision = PlanningEngine.plan(
    provider="groq",
    model="llama-3.3-70b-versatile",
    temperature=0,
    user_message="What is 527 * 983?",
)

print(decision)