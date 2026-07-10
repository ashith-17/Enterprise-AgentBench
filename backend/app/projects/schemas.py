from pydantic import BaseModel, ConfigDict


class ProjectCreateRequest(BaseModel):
    """
    Create project request.
    """

    organization_id: int
    name: str
    description: str | None = None


class ProjectResponse(BaseModel):
    """
    Project response.
    """

    model_config = ConfigDict(
        from_attributes=True,
    )

    id: int
    organization_id: int
    name: str
    description: str | None
    status: str
    is_active: bool