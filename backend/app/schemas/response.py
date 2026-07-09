from typing import Any

from pydantic import BaseModel


class SuccessResponse(BaseModel):
    """
    Standard success response model.
    """

    success: bool = True
    message: str
    data: Any