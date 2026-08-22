from sqlalchemy.orm import Session

from app.database.models.document import Document


class DocumentRepository:
    """
    Handles all database operations for documents.
    """

    def __init__(
        self,
        db: Session,
    ):
        self.db = db

    def create(
        self,
        document: Document,
    ) -> Document:
        """
        Create a new document.
        """

        self.db.add(document)
        self.db.flush()
        self.db.refresh(document)

        return document

    def get_active_by_id(
        self,
        document_id: int,
    ) -> Document | None:
        """
        Return an active document by ID.
        """

        return (
            self.db.query(Document)
            .filter(
                Document.id == document_id,
                Document.is_active.is_(True),
            )
            .first()
        )

    def get_by_hash(
        self,
        file_hash: str,
    ) -> Document | None:
        """
        Return an active document with the given
        SHA-256 file hash.
        """

        return (
            self.db.query(Document)
            .filter(
                Document.file_hash == file_hash,
                Document.is_active.is_(True),
            )
            .first()
        )

    def list_by_project(
        self,
        project_id: int,
    ) -> list[Document]:
        """
        Return all active documents belonging
        to a project.
        """

        return (
            self.db.query(Document)
            .filter(
                Document.project_id == project_id,
                Document.is_active.is_(True),
            )
            .order_by(
                Document.id.asc(),
            )
            .all()
        )

    def update(
        self,
        document: Document,
    ) -> Document:
        """
        Update an existing document.
        """

        self.db.flush()
        self.db.refresh(document)

        return document

    def soft_delete(
        self,
        document: Document,
    ) -> None:
        """
        Soft delete a document.
        """

        document.is_active = False

        self.db.flush()