from sqlalchemy.orm import Session

from app.database.models.membership import Membership


class MembershipRepository:
    """
    Repository for membership operations.
    """

    def __init__(
        self,
        db: Session,
    ):
        self.db = db

    def create(
        self,
        membership: Membership,
    ) -> Membership:
        """
        Create a membership.
        """

        self.db.add(membership)
        self.db.flush()
        self.db.refresh(membership)

        return membership

    def get_user_membership(
        self,
        user_id: int,
        organization_id: int,
    ) -> Membership | None:
        """
        Return a user's membership
        in an organization.
        """

        return (
            self.db.query(Membership)
            .filter(
                Membership.user_id == user_id,
                Membership.organization_id == organization_id,
                Membership.is_active.is_(True),
            )
            .first()
        )

    def get_user_memberships(
        self,
        user_id: int,
    ) -> list[Membership]:
        """
        Return all active memberships
        for a user.
        """

        return (
            self.db.query(Membership)
            .filter(
                Membership.user_id == user_id,
                Membership.is_active.is_(True),
            )
            .all()
        )
    
    