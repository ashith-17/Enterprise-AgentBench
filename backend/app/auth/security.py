from datetime import datetime, timedelta, timezone
from typing import Any

import jwt
from pwdlib import PasswordHash


password_hasher = PasswordHash.recommended()


def hash_password(password: str) -> str:
    """
    Hash a plaintext password.
    """
    return password_hasher.hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str,
) -> bool:
    """
    Verify a plaintext password against its hash.
    """
    return password_hasher.verify(
        plain_password,
        hashed_password,
    )


def create_access_token(
    subject: str,
    secret_key: str,
    algorithm: str,
    expires_delta: timedelta,
) -> str:
    """
    Create a signed JWT access token.
    """

    expire = datetime.now(timezone.utc) + expires_delta

    payload: dict[str, Any] = {
        "sub": subject,
        "exp": expire,
    }

    return jwt.encode(
        payload,
        secret_key,
        algorithm=algorithm,
    )
    
def decode_access_token(
    token: str,
    secret_key: str,
    algorithms: list[str],
) -> dict[str, Any]:
    """
    Decode and verify a JWT access token.
    """

    return jwt.decode(
        token,
        secret_key,
        algorithms=algorithms,
    )