from dataclasses import dataclass
from dataclasses import field


@dataclass
class ToolResult:
    """
    Standard result returned by every tool.
    """

    success: bool

    output: str

    metadata: dict = field(
        default_factory=dict,
    )