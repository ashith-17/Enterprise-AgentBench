from sqlalchemy.orm import Session

from app.database.models.organization import Organization


class OrganizationRepository:
    """
    Repository for organization database operations.
    """

    def __init__(
        self,
        db: Session,
    ):
        self.db = db

    def create(
        self,
        organization: Organization,
    ) -> Organization:

        self.db.add(organization)
        self.db.flush()
        self.db.refresh(organization)

        return organization

    def get_by_id(
        self,
        organization_id: int,
    ) -> Organization | None:

        return (
            self.db.query(Organization)
            .filter(
                Organization.id == organization_id,
            )
            .first()
        )

    def get_by_slug(
        self,
        slug: str,
    ) -> Organization | None:

        return (
            self.db.query(Organization)
            .filter(
                Organization.slug == slug,
            )
            .first()
        )

    def get_by_name(
        self,
        name: str,
    ) -> Organization | None:

        return (
            self.db.query(Organization)
            .filter(
                Organization.name == name,
            )
            .first()
        )

    def list_all(
        self,
    ) -> list[Organization]:

        return (
            self.db.query(Organization)
            .order_by(
                Organization.name,
            )
            .all()
        )
    def get_many(
        self,
        organization_ids: list[int],
    ) -> list[Organization]:

        return (
            self.db.query(Organization)
            .filter(
                 Organization.id.in_(organization_ids),
           )
           .all()
        )