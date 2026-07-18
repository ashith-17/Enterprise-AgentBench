from dataclasses import dataclass
from dataclasses import field


@dataclass
class AgentAction:
    """
    Represents one planner decision.
    """

    action: str

    tool: str | None = None

    arguments: dict = field(
        default_factory=dict,
    )

    reasoning: str = ""

    confidence: float = 1.0