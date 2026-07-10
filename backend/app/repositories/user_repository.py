from sqlalchemy.orm import Session

from app.database.models.user import User


class UserRepository:
    """
    Repository for user database operations.
    """

    def __init__(
        self,
        db: Session,
    ):
        self.db = db

    def create(
        self,
        user: User,
    ) -> User:
        """
        Create a new user.
        """

        self.db.add(user)
        self.db.flush()
        self.db.refresh(user)

        return user

    def get_by_id(
        self,
        user_id: int,
    ) -> User | None:
        """
        Get user by ID.
        """

        return (
            self.db.query(User)
            .filter(
                User.id == user_id,
            )
            .first()
        )

    def get_by_email(
        self,
        email: str,
    ) -> User | None:
        """
        Get user by email.
        """

        return (
            self.db.query(User)
            .filter(
                User.email == email,
            )
            .first()
        )

    def update(
        self,
        user: User,
    ) -> User:
        """
        Update user.
        """

        self.db.flush()
        self.db.refresh(user)

        return user

    def delete(
        self,
        user: User,
    ) -> None:
        """
        Delete user.
        """

        self.db.delete(user)
        self.db.flush()