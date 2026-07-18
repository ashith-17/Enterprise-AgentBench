from sqlalchemy.orm import Session

from app.database.models.agent import Agent


class AgentRepository:
    """
   Repository for agent operations.
    """

    def __init__(
        self,
        db: Session,
    ):
        self.db = db

    def create(
        self,
        agent: Agent,
    ) -> Agent:
        """
        Create a new agent.
        """

        self.db.add(agent)
        self.db.flush()
        self.db.refresh(agent)

        return agent

    def get_active_by_id(
        self,
        agent_id: int,
    ) -> Agent | None:
        """
        Return an active agent by ID.
        """

        return (
            self.db.query(Agent)
            .filter(
                Agent.id == agent_id,
                Agent.is_active.is_(True),
            )
            .first()
        )

    def get_by_id(
        self,
        agent_id: int,
    ) -> Agent | None:
        """
        Backward-compatible alias.
        """

        return self.get_active_by_id(
            agent_id,
        )

    def list_by_project(
        self,
        project_id: int,
    ) -> list[Agent]:
        """
        Return all active agents belonging to a project.
        """

        return (
            self.db.query(Agent)
            .filter(
                Agent.project_id == project_id,
                Agent.is_active.is_(True),
            )
            .order_by(Agent.id)
            .all()
        )

    def update(
        self,
        agent: Agent,
    ) -> Agent:
        """
        Update an existing agent.
        """

        self.db.flush()
        self.db.refresh(agent)

        return agent

    def soft_delete(
        self,
        agent: Agent,
    ) -> None:
        """
        Soft delete an agent.
        """

        agent.is_active = False

        self.db.flush()