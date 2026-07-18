from abc import ABC
from abc import abstractmethod

from app.ai.tools.tool_context import ToolContext


class BaseTool(ABC):
    """
    Base class for all AI tools.
    """

    NAME = ""

    DESCRIPTION = ""

    EXAMPLES: list[str] = []

    PARAMETERS: dict[str, str] = {}

    def __init__(
        self,
        context: ToolContext,
    ):
        self.context = context

    @property
    def name(self):
        return self.NAME

    @property
    def description(self):
        return self.DESCRIPTION

    @property
    def examples(self):
        return self.EXAMPLES

    @property
    def parameters(self):
        return self.PARAMETERS

    @abstractmethod
    def execute(
        self,
        **kwargs,
    ):
        pass