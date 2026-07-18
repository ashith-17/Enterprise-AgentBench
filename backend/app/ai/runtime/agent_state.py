from dataclasses import dataclass
from dataclasses import field

from app.ai.runtime.observation import Observation


@dataclass
class AgentState:
    """
    Represents the execution state
    of an AI agent.
    """

    messages: list[dict]

    observations: list[Observation] = field(
        default_factory=list,
    )

    step: int = 0

    max_steps: int = 5