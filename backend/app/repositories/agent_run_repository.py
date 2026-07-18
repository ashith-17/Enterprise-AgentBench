from sqlalchemy.orm import Session
from datetime import datetime
from app.common.enums import RunStatus
from app.database.models.agent_run import AgentRun


class AgentRunRepository:
    """
    Repository for AgentRun operations.
    """

    def __init__(
        self,
        db: Session,
    ):
        self.db = db

    def create(
        self,
        run: AgentRun,
    ) -> AgentRun:
        """
        Create a new agent run.
        """

        self.db.add(run)
        self.db.flush()
        self.db.refresh(run)

        return run

    def get_by_id(
        self,
        run_id: int,
    ) -> AgentRun | None:
        """
        Return an agent run by ID.
        """

        return (
            self.db.query(AgentRun)
            .filter(
                AgentRun.id == run_id,
            )
            .first()
        )

    def mark_running(
        self,
        run: AgentRun,
    ) -> AgentRun:
        """
        Mark a run as running.
        """

        run.status = RunStatus.RUNNING.value

        self.db.flush()
        self.db.refresh(run)

        return run

    def mark_completed(
        self,
        run: AgentRun,
    ) -> AgentRun:
        """
        Mark a run as completed.
        """
        run.status = RunStatus.COMPLETED.value
        run.completed_at = datetime.utcnow()
        self.db.flush()
        self.db.refresh(run)
        return run

    def mark_failed(
        self,
        run: AgentRun,
        error_message: str,
    ) -> AgentRun:
        """
        Mark a run as failed.
     """
        run.status = RunStatus.FAILED.value
        run.error_message = error_message
        run.completed_at = datetime.utcnow()
        self.db.flush()
        self.db.refresh(run)
        return run

    def update_metrics(
        self,
        run: AgentRun,
        *,
        latency_ms: float,
        prompt_tokens: int,
        completion_tokens: int,
        total_tokens: int,
        estimated_cost: float,
    ) -> AgentRun:
        """
        Update runtime metrics.
        """

        run.latency_ms = latency_ms
        run.prompt_tokens = prompt_tokens
        run.completion_tokens = completion_tokens
        run.total_tokens = total_tokens
        run.estimated_cost = estimated_cost

        self.db.flush()
        self.db.refresh(run)

        return run