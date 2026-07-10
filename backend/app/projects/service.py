from sqlalchemy.orm import Session

from app.database.models.project import Project
from app.database.models.user import User
from app.projects.schemas import (
    ProjectCreateRequest,
    ProjectResponse,
)
from app.repositories.membership_repository import MembershipRepository
from app.repositories.project_repository import ProjectRepository


class ProjectService:
    """
    Project business logic.
    """

    def __init__(
        self,
        db: Session,
    ):
        self.db = db
        self.project_repository = ProjectRepository(db)
        self.membership_repository = MembershipRepository(db)

    def create(
        self,
        request: ProjectCreateRequest,
        current_user: User,
    ) -> ProjectResponse:

        membership = (
            self.membership_repository.get_user_membership(
                current_user.id,
                request.organization_id,
            )
        )

        if membership is None:
            raise PermissionError(
                "You are not a member of this organization."
            )

        project = Project(
            organization_id=request.organization_id,
            name=request.name,
            description=request.description,
        )

        project = self.project_repository.create(project)

        self.db.commit()
        self.db.refresh(project)

        return ProjectResponse.model_validate(project)

    def list_projects(
        self,
        current_user: User,
    ) -> list[ProjectResponse]:

        memberships = (
            self.membership_repository.get_user_memberships(
                current_user.id,
            )
        )

        organization_ids = [
            membership.organization_id
            for membership in memberships
        ]

        projects = (
            self.project_repository.list_by_organizations(
                organization_ids,
            )
        )

        return [
            ProjectResponse.model_validate(project)
            for project in projects
        ]

    def get_project(
        self,
        project_id: int,
        current_user: User,
    ) -> ProjectResponse:
        """
        Return a single project if
        the user has access.
        """

        project = (
            self.project_repository.get_active_by_id(
                project_id,
            )
        )

        if project is None:
            raise LookupError(
                "Project not found."
            )

        membership = (
            self.membership_repository.get_user_membership(
                current_user.id,
                project.organization_id,
            )
        )

        if membership is None:
            raise PermissionError(
                "You are not allowed to access this project."
            )

        return ProjectResponse.model_validate(project)