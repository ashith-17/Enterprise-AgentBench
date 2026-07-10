from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.dependencies import get_db
from app.organizations.schemas import (
    OrganizationCreateRequest,
    OrganizationResponse,
)
from app.organizations.service import OrganizationService
from app.auth.dependencies import get_current_user
from app.database.models.user import User

router = APIRouter(
    prefix="/organizations",
    tags=["Organizations"],
)


@router.post(
    "",
    response_model=OrganizationResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_organization(
    request: OrganizationCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Create a new organization.
    """

    service = OrganizationService(db)

    try:
        return service.create(
            request=request,
            current_user=current_user,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
    
@router.get(
    "/me",
    response_model=list[OrganizationResponse],
)
def my_organizations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Return organizations of the authenticated user.
    """

    service = OrganizationService(db)

    return service.list_my_organizations(
        current_user,
    )