from sqlalchemy.orm import Session

from app.agents.schemas import (
    AgentCreateRequest,
    AgentResponse,
    AgentUpdateRequest,
)
from app.database.models.agent import Agent
from app.database.models.user import User
from app.repositories.agent_repository import AgentRepository
from app.repositories.membership_repository import MembershipRepository
from app.repositories.project_repository import ProjectRepository


class AgentService:
    """
    Agent business logic.
    """

    def __init__(
        self,
        db: Session,
    ):
        self.db = db

        self.agent_repository = AgentRepository(db)
        self.project_repository = ProjectRepository(db)
        self.membership_repository = MembershipRepository(db)

    def create(
        self,
        request: AgentCreateRequest,
        current_user: User,
    ) -> AgentResponse:
        """
        Create a new agent.
        """

        project = self.project_repository.get_active_by_id(
            request.project_id,
        )

        if project is None:
            raise LookupError(
                "Project not found."
            )

        membership = (
            self.membership_repository.get_user_membership(
                current_user.id,
                project.organization_id,
            )
        )

        if membership is None:
            raise PermissionError(
                "You are not allowed to access this project."
            )

        agent = Agent(
            project_id=request.project_id,
            name=request.name,
            description=request.description,
        )

        agent = self.agent_repository.create(
            agent,
        )

        self.db.commit()
        self.db.refresh(agent)

        return AgentResponse.model_validate(
            agent,
        )

    def list_agents(
        self,
        project_id: int,
        current_user: User,
    ) -> list[AgentResponse]:
        """
        List all agents in a project.
        """

        project = self.project_repository.get_active_by_id(
            project_id,
        )

        if project is None:
            raise LookupError(
                "Project not found."
            )

        membership = (
            self.membership_repository.get_user_membership(
                current_user.id,
                project.organization_id,
            )
        )

        if membership is None:
            raise PermissionError(
                "You are not allowed to access this project."
            )

        agents = self.agent_repository.list_by_project(
            project_id,
        )

        return [
            AgentResponse.model_validate(
                agent,
            )
            for agent in agents
        ]

    def get_agent(
        self,
        agent_id: int,
        current_user: User,
    ) -> AgentResponse:
        """
        Return one agent.
        """

        agent = self.agent_repository.get_active_by_id(
            agent_id,
        )

        if agent is None:
            raise LookupError(
                "Agent not found."
            )

        project = self.project_repository.get_active_by_id(
            agent.project_id,
        )

        if project is None:
            raise LookupError(
                "Project not found."
            )

        membership = (
            self.membership_repository.get_user_membership(
                current_user.id,
                project.organization_id,
            )
        )

        if membership is None:
            raise PermissionError(
                "You are not allowed to access this agent."
            )

        return AgentResponse.model_validate(
            agent,
        )

    def update(
        self,
        agent_id: int,
        request: AgentUpdateRequest,
        current_user: User,
    ) -> AgentResponse:
        """
        Update an agent.
        """

        agent = self.agent_repository.get_active_by_id(
            agent_id,
        )

        if agent is None:
            raise LookupError(
                "Agent not found."
            )

        project = self.project_repository.get_active_by_id(
            agent.project_id,
        )

        if project is None:
            raise LookupError(
                "Project not found."
            )

        membership = (
            self.membership_repository.get_user_membership(
                current_user.id,
                project.organization_id,
            )
        )

        if membership is None:
            raise PermissionError(
                "You are not allowed to update this agent."
            )

        agent.name = request.name
        agent.description = request.description

        agent = self.agent_repository.update(
            agent,
        )

        self.db.commit()
        self.db.refresh(agent)

        return AgentResponse.model_validate(
            agent,
        )

    def delete(
        self,
        agent_id: int,
        current_user: User,
    ) -> None:
        """
        Soft delete an agent.
        """

        agent = self.agent_repository.get_active_by_id(
            agent_id,
        )

        if agent is None:
            raise LookupError(
                "Agent not found."
            )

        project = self.project_repository.get_active_by_id(
            agent.project_id,
        )

        if project is None:
            raise LookupError(
                "Project not found."
            )

        membership = (
            self.membership_repository.get_user_membership(
                current_user.id,
                project.organization_id,
            )
        )

        if membership is None:
            raise PermissionError(
                "You are not allowed to delete this agent."
            )

        self.agent_repository.soft_delete(
            agent,
        )

        self.db.commit()