from sqlalchemy.orm import Session

from app.database.models.conversation import Conversation


class ConversationRepository:
    """
    Repository for conversation operations.
    """

    def __init__(
        self,
        db: Session,
    ):
        self.db = db

    def create(
        self,
        conversation: Conversation,
    ) -> Conversation:
        """
        Create conversation.
        """

        self.db.add(conversation)
        self.db.flush()
        self.db.refresh(conversation)

        return conversation

    def get_active_by_id(
        self,
        conversation_id: int,
    ) -> Conversation | None:
        """
        Return active conversation.
        """

        return (
            self.db.query(Conversation)
            .filter(
                Conversation.id == conversation_id,
                Conversation.is_active.is_(True),
            )
            .first()
        )

    def list_by_project(
        self,
        project_id: int,
    ) -> list[Conversation]:
        """
        Return conversations for project.
        """

        return (
            self.db.query(Conversation)
            .filter(
                Conversation.project_id == project_id,
                Conversation.is_active.is_(True),
            )
            .order_by(Conversation.id.desc())
            .all()
        )

    def update(
        self,
        conversation: Conversation,
    ) -> Conversation:
        """
        Update conversation.
        """

        self.db.flush()
        self.db.refresh(conversation)

        return conversation

    def soft_delete(
        self,
        conversation: Conversation,
    ) -> None:
        """
        Soft delete conversation.
        """

        conversation.is_active = False

        self.db.flush()