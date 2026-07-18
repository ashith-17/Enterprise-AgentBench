from sqlalchemy.orm import Session

from app.database.models.agent_config import AgentConfig


class AgentConfigRepository:
    """
    Repository for AgentConfig operations.
    """

    def __init__(
        self,
        db: Session,
    ):
        self.db = db

    def create(
        self,
        config: AgentConfig,
    ) -> AgentConfig:
        """
        Create a new configuration.
        """

        self.db.add(config)
        self.db.flush()
        self.db.refresh(config)

        return config

    def get_by_id(
        self,
        config_id: int,
    ) -> AgentConfig | None:
        """
        Return a configuration by ID.
        """

        return (
            self.db.query(AgentConfig)
            .filter(
                AgentConfig.id == config_id,
            )
            .first()
        )

    def get_published_config(
        self,
        agent_id: int,
    ) -> AgentConfig | None:
        """
        Return the currently published
        configuration for an agent.
        """

        return (
            self.db.query(AgentConfig)
            .filter(
                AgentConfig.agent_id == agent_id,
                AgentConfig.is_published.is_(True),
            )
            .order_by(
                AgentConfig.version.desc(),
            )
            .first()
        )

    def list_versions(
        self,
        agent_id: int,
    ) -> list[AgentConfig]:
        """
        Return every configuration
        version for an agent.
        """

        return (
            self.db.query(AgentConfig)
            .filter(
                AgentConfig.agent_id == agent_id,
            )
            .order_by(
                AgentConfig.version.desc(),
            )
            .all()
        )