from sqlalchemy.orm import Session

from app.database.models.message import Message
from app.database.models.user import User
from app.messages.schemas import (
    MessageCreateRequest,
    MessageResponse,
    MessageUpdateRequest,
)
from app.repositories.conversation_repository import ConversationRepository
from app.repositories.membership_repository import MembershipRepository
from app.repositories.message_repository import MessageRepository
from app.repositories.project_repository import ProjectRepository
from app.database.models.agent import Agent
from app.llm.service import LLMService
from app.repositories.agent_repository import AgentRepository

class MessageService:
    """
    Message business logic.
    """

    def __init__(
        self,
        db: Session,
    ):
        self.db = db

        self.message_repository = MessageRepository(db)
        self.conversation_repository = ConversationRepository(db)
        self.project_repository = ProjectRepository(db)
        self.membership_repository = MembershipRepository(db)
        self.agent_repository = AgentRepository(db)
        self.llm_service = LLMService()

    def create(
        self,
        request: MessageCreateRequest,
        current_user: User,
    ) -> MessageResponse:
        """
        Create a message.
        """

        conversation = (
            self.conversation_repository.get_active_by_id(
                request.conversation_id,
            )
        )

        if conversation is None:
            raise LookupError(
                "Conversation not found."
            )

        project = self.project_repository.get_active_by_id(
            conversation.project_id,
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

        message = Message(
            conversation_id=request.conversation_id,
            role=request.role,
            content=request.content,
            model_name=None,
            prompt_tokens=0,
            completion_tokens=0,
            total_tokens=0,
            latency=None,
        )

        self.message_repository.create(message)

        self.db.commit()
        self.db.refresh(message)

        return MessageResponse.model_validate(message)

    def list_messages(
        self,
        conversation_id: int,
        current_user: User,
    ) -> list[MessageResponse]:
        """
        Return all messages for a conversation.
        """

        conversation = (
            self.conversation_repository.get_active_by_id(
                conversation_id,
            )
        )

        if conversation is None:
            raise LookupError(
                "Conversation not found."
            )

        project = self.project_repository.get_active_by_id(
            conversation.project_id,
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

        messages = (
            self.message_repository.list_by_conversation(
                conversation_id,
            )
        )

        return [
            MessageResponse.model_validate(message)
            for message in messages
        ]

    def get_message(
        self,
        message_id: int,
        current_user: User,
    ) -> MessageResponse:
        """
        Return one message.
        """

        message = (
            self.message_repository.get_active_by_id(
                message_id,
            )
        )

        if message is None:
            raise LookupError(
                "Message not found."
            )

        conversation = (
            self.conversation_repository.get_active_by_id(
                message.conversation_id,
            )
        )

        project = self.project_repository.get_active_by_id(
            conversation.project_id,
        )

        membership = (
            self.membership_repository.get_user_membership(
                current_user.id,
                project.organization_id,
            )
        )

        if membership is None:
            raise PermissionError(
                "You are not allowed to access this message."
            )

        return MessageResponse.model_validate(message)

    def update(
        self,
        message_id: int,
        request: MessageUpdateRequest,
        current_user: User,
    ) -> MessageResponse:
        """
        Update a message.
        """

        message = (
            self.message_repository.get_active_by_id(
                message_id,
            )
        )

        if message is None:
            raise LookupError(
                "Message not found."
            )

        conversation = (
            self.conversation_repository.get_active_by_id(
                message.conversation_id,
            )
        )

        project = self.project_repository.get_active_by_id(
            conversation.project_id,
        )

        membership = (
            self.membership_repository.get_user_membership(
                current_user.id,
                project.organization_id,
            )
        )

        if membership is None:
            raise PermissionError(
                "You are not allowed to update this message."
            )

        message.content = request.content

        self.message_repository.update(message)

        self.db.commit()
        self.db.refresh(message)

        return MessageResponse.model_validate(message)

    def delete(
        self,
        message_id: int,
        current_user: User,
    ) -> None:
        """
        Soft delete a message.
        """

        message = (
            self.message_repository.get_active_by_id(
                message_id,
            )
        )

        if message is None:
            raise LookupError(
                "Message not found."
            )

        conversation = (
            self.conversation_repository.get_active_by_id(
                message.conversation_id,
            )
        )

        project = self.project_repository.get_active_by_id(
            conversation.project_id,
        )

        membership = (
            self.membership_repository.get_user_membership(
                current_user.id,
                project.organization_id,
            )
        )

        if membership is None:
            raise PermissionError(
                "You are not allowed to delete this message."
            )

        self.message_repository.delete(message)

        self.db.commit()