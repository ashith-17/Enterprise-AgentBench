from pydantic import BaseModel, ConfigDict


class AgentCreateRequest(BaseModel):
    """
    Create agent request.
    """

    project_id: int
    name: str
    description: str | None = None
    agent_type: str = "assistant"
    model_name: str = "gpt-4o-mini"
    system_prompt: str = "You are a helpful assistant."
    temperature: float = 0.7


class AgentUpdateRequest(BaseModel):
    """
    Update agent request.
    """

    name: str
    description: str | None = None
    agent_type: str
    model_name: str
    system_prompt: str
    temperature: float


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
    agent_type: str
    model_name: str
    system_prompt: str
    temperature: float
    is_active: bool