from sqlalchemy.orm import Session

from app.conversations.schemas import (
    ConversationCreateRequest,
    ConversationResponse,
    ConversationUpdateRequest,
)
from app.database.models.conversation import Conversation
from app.database.models.user import User
from app.repositories.agent_repository import AgentRepository
from app.repositories.conversation_repository import ConversationRepository
from app.repositories.membership_repository import MembershipRepository
from app.repositories.project_repository import ProjectRepository


class ConversationService:
    """
    Conversation business logic.
    """

    def __init__(
        self,
        db: Session,
    ):
        self.db = db

        self.conversation_repository = ConversationRepository(db)
        self.project_repository = ProjectRepository(db)
        self.agent_repository = AgentRepository(db)
        self.membership_repository = MembershipRepository(db)

    def create(
        self,
        request: ConversationCreateRequest,
        current_user: User,
    ) -> ConversationResponse:
        """
        Create a conversation.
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

        agent = self.agent_repository.get_active_by_id(
            request.agent_id,
        )

        if agent is None:
            raise LookupError(
                "Agent not found."
            )

        if agent.project_id != project.id:
            raise ValueError(
                "Agent does not belong to this project."
            )

        conversation = Conversation(
            project_id=request.project_id,
            agent_id=request.agent_id,
            title=request.title,
            created_by=current_user.id,
        )

        conversation = self.conversation_repository.create(
            conversation
        )

        self.db.commit()
        self.db.refresh(conversation)

        return ConversationResponse.model_validate(
            conversation
        )

    def list_conversations(
        self,
        project_id: int,
        current_user: User,
    ) -> list[ConversationResponse]:
        """
        List project conversations.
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

        conversations = (
            self.conversation_repository.list_by_project(
                project_id
            )
        )

        return [
            ConversationResponse.model_validate(
                conversation
            )
            for conversation in conversations
        ]

    def get_conversation(
        self,
        conversation_id: int,
        current_user: User,
    ) -> ConversationResponse:
        """
        Return one conversation.
        """

        conversation = (
            self.conversation_repository.get_active_by_id(
                conversation_id
            )
        )

        if conversation is None:
            raise LookupError(
                "Conversation not found."
            )

        project = self.project_repository.get_active_by_id(
            conversation.project_id
        )

        membership = (
            self.membership_repository.get_user_membership(
                current_user.id,
                project.organization_id,
            )
        )

        if membership is None:
            raise PermissionError(
                "You are not allowed to access this conversation."
            )

        return ConversationResponse.model_validate(
            conversation
        )

    def update(
        self,
        conversation_id: int,
        request: ConversationUpdateRequest,
        current_user: User,
    ) -> ConversationResponse:
        """
        Update conversation.
        """

        conversation = (
            self.conversation_repository.get_active_by_id(
                conversation_id
            )
        )

        if conversation is None:
            raise LookupError(
                "Conversation not found."
            )

        project = self.project_repository.get_active_by_id(
            conversation.project_id
        )

        membership = (
            self.membership_repository.get_user_membership(
                current_user.id,
                project.organization_id,
            )
        )

        if membership is None:
            raise PermissionError(
                "You are not allowed to update this conversation."
            )

        conversation.title = request.title
        conversation.status = request.status

        conversation = (
            self.conversation_repository.update(
                conversation
            )
        )

        self.db.commit()
        self.db.refresh(conversation)

        return ConversationResponse.model_validate(
            conversation
        )

    def delete(
        self,
        conversation_id: int,
        current_user: User,
    ) -> None:
        """
        Soft delete conversation.
        """

        conversation = (
            self.conversation_repository.get_active_by_id(
                conversation_id
            )
        )

        if conversation is None:
            raise LookupError(
                "Conversation not found."
            )

        project = self.project_repository.get_active_by_id(
            conversation.project_id
        )

        membership = (
            self.membership_repository.get_user_membership(
                current_user.id,
                project.organization_id,
            )
        )

        if membership is None:
            raise PermissionError(
                "You are not allowed to delete this conversation."
            )

        self.conversation_repository.soft_delete(
            conversation
        )

        self.db.commit()