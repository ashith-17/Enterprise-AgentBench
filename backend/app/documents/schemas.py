from datetime import datetime

from pydantic import BaseModel
from pydantic import ConfigDict


class DocumentCreateRequest(BaseModel):
    """
    Create document request.
    """

    project_id: int


class DocumentResponse(BaseModel):
    """
    Document response.
    """

    model_config = ConfigDict(
        from_attributes=True,
    )

    id: int

    project_id: int

    uploaded_by: int

    filename: str

    file_type: str

    file_size: int

    storage_path: str

    status: str

    created_at: datetime

    is_active: bool