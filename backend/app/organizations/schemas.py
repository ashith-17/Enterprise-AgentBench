from pydantic import BaseModel, ConfigDict, Field


class OrganizationCreateRequest(BaseModel):
    """
    Request schema for creating an organization.
    """

    name: str = Field(
        min_length=2,
        max_length=255,
    )

    slug: str = Field(
        min_length=2,
        max_length=255,
    )

    description: str | None = None

    website: str | None = None


class OrganizationResponse(BaseModel):
    """
    Response schema.
    """

    id: int
    name: str
    slug: str
    description: str | None
    website: str | None
    is_active: bool

    model_config = ConfigDict(
        from_attributes=True,
    )