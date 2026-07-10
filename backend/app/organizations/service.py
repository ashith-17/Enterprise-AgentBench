from sqlalchemy.orm import Session

from app.database.models.membership import (
    Membership,
    MembershipRole,
)
from app.database.models.organization import Organization
from app.database.models.user import User
from app.organizations.schemas import (
    OrganizationCreateRequest,
    OrganizationResponse,
)
from app.repositories.membership_repository import MembershipRepository
from app.repositories.organization_repository import OrganizationRepository
from app.database.models.user import User

class OrganizationService:
    """
    Organization business logic.
    """

    def __init__(
        self,
        db: Session,
    ):
        self.db = db
        self.organization_repository = OrganizationRepository(db)
        self.membership_repository = MembershipRepository(db)

    def create(
        self,
        request: OrganizationCreateRequest,
        current_user: User,
    ) -> OrganizationResponse:

        existing = self.organization_repository.get_by_slug(
            request.slug,
        )

        if existing:
            raise ValueError(
                "Organization slug already exists."
            )

        organization = Organization(
            name=request.name,
            slug=request.slug,
            description=request.description,
            website=request.website,
        )

        organization = self.organization_repository.create(
            organization,
        )

        membership = Membership(
            user_id=current_user.id,
            organization_id=organization.id,
            role=MembershipRole.OWNER.value,
        )

        self.membership_repository.create(
            membership,
        )

        self.db.commit()

        self.db.refresh(
            organization,
        )

        return OrganizationResponse.model_validate(
            organization,
        )
    
    def list_my_organizations(
        self,
        current_user: User,
    ) -> list[OrganizationResponse]:
       """
       Return organizations the current user belongs to.
       """

       memberships = (
          self.membership_repository
          .list_user_memberships(
          current_user.id,
        )
        )

       organization_ids = [
          membership.organization_id
          for membership in memberships
        ]

       organizations = (
         self.organization_repository
         .get_many(
             organization_ids,
        )
        )

       return [
        OrganizationResponse.model_validate(org)
        for org in organizations
     ]