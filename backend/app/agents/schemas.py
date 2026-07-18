from pydantic import BaseModel
from pydantic import ConfigDict


class AgentCreateRequest(BaseModel):
    """
    Create agent request.
    """

    project_id: int
    name: str
    description: str | None = None


class AgentUpdateRequest(BaseModel):
    """
    Update agent request.
    """

    name: str
    description: str | None = None


class AgentResponse(BaseModel):
    """
    Agent response.
    """

    model_config = ConfigDict(
        from_attributes=True,
    )

    id: int
    project_id: int
    name: str
    description: str | None
    is_active: bool