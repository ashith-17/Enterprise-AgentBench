from dataclasses import dataclass

from sqlalchemy.orm import Session


@dataclass(slots=True)
class ToolContext:
    """
    Shared runtime context available
    to every tool.
    """

    db: Session

    provider: str

    model: str

    tools_enabled: bool = False