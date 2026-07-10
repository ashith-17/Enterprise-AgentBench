from sqlalchemy.orm import Session

from app.database.models.project import Project


class ProjectRepository:
    """
    Repository for project operations.
    """

    def __init__(
        self,
        db: Session,
    ):
        self.db = db

    def create(
        self,
        project: Project,
    ) -> Project:
        """
        Create a project.
        """

        self.db.add(project)
        self.db.flush()
        self.db.refresh(project)

        return project

    def get_by_id(
        self,
        project_id: int,
    ) -> Project | None:
        """
        Return project by ID.
        """

        return (
            self.db.query(Project)
            .filter(Project.id == project_id)
            .first()
        )

    def list_by_organization(
        self,
        organization_id: int,
    ) -> list[Project]:
        """
        Return active projects
        for one organization.
        """

        return (
            self.db.query(Project)
            .filter(
                Project.organization_id == organization_id,
                Project.is_active.is_(True),
            )
            .all()
        )

    def list_by_organizations(
        self,
        organization_ids: list[int],
    ) -> list[Project]:
        """
        Return active projects
        for multiple organizations.
        """

        if not organization_ids:
            return []

        return (
            self.db.query(Project)
            .filter(
                Project.organization_id.in_(organization_ids),
                Project.is_active.is_(True),
            )
            .order_by(Project.id)
            .all()
        )

    def get_active_by_id(
        self,
        project_id: int,
    ) -> Project | None:
        """
        Return an active project by ID.
        """

        return (
            self.db.query(Project)
            .filter(
                Project.id == project_id,
                Project.is_active.is_(True),
            )
            .first()
        )