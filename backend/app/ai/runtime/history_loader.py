from app.database.models.message import Message
from app.repositories.message_repository import MessageRepository


class HistoryLoader:
    """
    Loads conversation history
    for the AI runtime.
    """

    def __init__(
        self,
        message_repository: MessageRepository,
    ):
        self.message_repository = message_repository

    def load(
        self,
        conversation_id: int,
    ) -> list[Message]:
        """
        Load all active messages
        in chronological order.
        """

        return (
            self.message_repository.list_by_conversation(
                conversation_id,
            )
        )