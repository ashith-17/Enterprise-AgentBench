from enum import Enum


class RunStatus(str, Enum):
    """
    Runtime status of an AI execution.
    """

    PENDING = "pending"

    RUNNING = "running"

    COMPLETED = "completed"

    FAILED = "failed"

    CANCELLED = "cancelled"