from sqlalchemy.orm import Session

from app.auth.schemas import TokenResponse
from app.auth.services.password_service import PasswordService
from app.auth.services.token_service import TokenService
from app.repositories.user_repository import UserRepository


class LoginService:
    """
    Login business logic.
    """

    def __init__(
        self,
        db: Session,
    ):
        self.user_repository = UserRepository(db)

    def login(
        self,
        email: str,
        password: str,
    ) -> TokenResponse:
        """
        Authenticate a user and return a JWT.
        """

        user = self.user_repository.get_by_email(
            email,
        )

        if user is None:
            raise ValueError(
                "Invalid email or password."
            )

        if not PasswordService.verify(
            password,
            user.password_hash,
        ):
            raise ValueError(
                "Invalid email or password."
            )

        access_token = TokenService.create_access_token(
            subject=user.email,
        )

        return TokenResponse(
            access_token=access_token,
        )