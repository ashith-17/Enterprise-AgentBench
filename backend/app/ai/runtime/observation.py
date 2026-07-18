from dataclasses import dataclass


@dataclass
class Observation:
    """
    Result produced by a tool.
    """

    tool: str

    output: str