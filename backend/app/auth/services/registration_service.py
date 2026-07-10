from sqlalchemy.orm import Session

from app.auth.schemas import RegisterRequest
from app.auth.security import hash_password
from app.database.models.user import User
from app.repositories.user_repository import UserRepository


class RegistrationService:
    """
    Registration business logic.
    """

    def __init__(
        self,
        db: Session,
    ):
        self.db = db
        self.user_repository = UserRepository(db)

    def register(
        self,
        request: RegisterRequest,
    ) -> User:
        """
        Register a new user.
        """

        existing_user = self.user_repository.get_by_email(
            request.email,
        )

        if existing_user:
            raise ValueError(
                "User already exists."
            )

        user = User(
            email=request.email,
            password_hash=hash_password(
                request.password,
            ),
            full_name=request.full_name,
            phone_number=request.phone_number,
        )

        user = self.user_repository.create(
            user,
        )

        self.db.commit()

        self.db.refresh(
            user,
        )

        return user