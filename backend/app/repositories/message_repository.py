from sqlalchemy.orm import Session

from app.database.models.message import Message


class MessageRepository:
    """
    Handles all database operations for messages.
    """

    def __init__(
        self,
        db: Session,
    ):
        self.db = db

    def create(
        self,
        message: Message,
    ) -> Message:
        """
        Create a new message.
        """

        self.db.add(message)
        self.db.flush()
        self.db.refresh(message)

        return message

    def get_active_by_id(
        self,
        message_id: int,
    ) -> Message | None:
        """
        Return an active message by ID.
        """

        return (
            self.db.query(Message)
            .filter(
                Message.id == message_id,
                Message.is_active.is_(True),
            )
            .first()
        )

    def list_by_conversation(
        self,
        conversation_id: int,
    ) -> list[Message]:
        """
        Return all active messages
        for a conversation.
        """

        return (
            self.db.query(Message)
            .filter(
                Message.conversation_id == conversation_id,
                Message.is_active.is_(True),
            )
            .order_by(Message.id.asc())
            .all()
        )

    def get_history(
        self,
        conversation_id: int,
    ) -> list[Message]:
        """
        Return the complete active conversation
        history ordered chronologically.
        """

        return (
            self.db.query(Message)
            .filter(
                Message.conversation_id == conversation_id,
                Message.is_active.is_(True),
            )
            .order_by(Message.created_at.asc())
            .all()
        )

    def update(
        self,
        message: Message,
    ) -> Message:
        """
        Update an existing message.
        """

        self.db.flush()
        self.db.refresh(message)

        return message

    def delete(
        self,
        message: Message,
    ) -> None:
        """
        Soft delete a message.
        """

        message.is_active = False

        self.db.flush()

    def create_user_message(
        self,
        *,
        conversation_id: int,
        content: str,
    ) -> Message:
        """
        Create a user message.
        """

        message = Message(
            conversation_id=conversation_id,
            role="user",
            content=content,
        )

        self.db.add(message)
        self.db.flush()
        self.db.refresh(message)

        return message

    def create_assistant_message(
        self,
        *,
        conversation_id: int,
        content: str,
    ) -> Message:
        """
        Create an assistant message.
        """

        message = Message(
            conversation_id=conversation_id,
            role="assistant",
            content=content,
        )

        self.db.add(message)
        self.db.flush()
        self.db.refresh(message)

        return message