from pydantic import BaseModel
from pydantic import ConfigDict


class ConversationCreateRequest(BaseModel):

    project_id: int
    agent_id: int
    title: str


class ConversationUpdateRequest(BaseModel):

    title: str
    status: str


class ConversationResponse(BaseModel):

    model_config = ConfigDict(
        from_attributes=True,
    )

    id: int
    project_id: int
    agent_id: int
    title: str
    status: str
    created_by: int
    is_active: bool