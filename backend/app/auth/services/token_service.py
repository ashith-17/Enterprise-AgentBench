from datetime import timedelta

from app.auth.security import create_access_token
from app.core.config import settings


class TokenService:
    """
    Service responsible for JWT token generation.
    """

    @staticmethod
    def create_access_token(
        subject: str,
    ) -> str:
        """
        Create a JWT access token.
        """

        return create_access_token(
            subject=subject,
            secret_key=settings.JWT_SECRET_KEY,
            algorithm=settings.JWT_ALGORITHM,
            expires_delta=timedelta(
                minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES,
            ),
        )