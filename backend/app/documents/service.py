import hashlib

from fastapi import HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from starlette.status import (
    HTTP_400_BAD_REQUEST,
    HTTP_409_CONFLICT,
)

from app.database.models.document import Document
from app.database.models.user import User
from app.document_processing.pipeline import DocumentPipeline
from app.documents.schemas import DocumentResponse
from app.repositories.document_repository import DocumentRepository
from app.repositories.membership_repository import MembershipRepository
from app.repositories.project_repository import ProjectRepository
from app.storage.local_storage import LocalStorage


class DocumentService:
    """
    Document business logic.
    """

    def __init__(
        self,
        db: Session,
    ):
        self.db = db

        self.document_repository = DocumentRepository(db)
        self.project_repository = ProjectRepository(db)
        self.membership_repository = MembershipRepository(db)

        self.storage = LocalStorage()
        self.document_pipeline = DocumentPipeline()

    def list_documents(
        self,
        project_id: int,
        current_user: User,
    ) -> list[DocumentResponse]:
        """
        Return project documents.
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

        documents = (
            self.document_repository.list_by_project(
                project_id,
            )
        )

        return [
            DocumentResponse.model_validate(
                document,
            )
            for document in documents
        ]

    def upload_document(
        self,
        *,
        project_id: int,
        file: UploadFile,
        current_user: User,
    ) -> DocumentResponse:
        """
        Upload and process a document.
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

        # ------------------------------------------
        # Validate file type
        # ------------------------------------------

        ALLOWED_TYPES = {
            "application/pdf",
            "text/plain",
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        }

        if file.content_type not in ALLOWED_TYPES:
            raise HTTPException(
                status_code=HTTP_400_BAD_REQUEST,
                detail=f"Unsupported file type: {file.content_type}",
            )

        # ------------------------------------------
        # Read uploaded file
        # ------------------------------------------

        file_bytes = file.file.read()

        if not file_bytes:
            raise HTTPException(
                status_code=HTTP_400_BAD_REQUEST,
                detail="Uploaded file is empty.",
            )

        # ------------------------------------------
        # Generate SHA-256 hash
        # ------------------------------------------

        file_hash = hashlib.sha256(
            file_bytes,
        ).hexdigest()

        # ------------------------------------------
        # Duplicate detection
        # ------------------------------------------

        existing_document = (
            self.document_repository.get_by_hash(
                file_hash,
            )
        )

        if existing_document is not None:
            raise HTTPException(
                status_code=HTTP_409_CONFLICT,
                detail="This document has already been uploaded.",
            )

        # Reset stream before saving.
        file.file.seek(0)

        # ------------------------------------------
        # Save file
        # ------------------------------------------

        _, storage_path = self.storage.save(
            file,
        )

        # ------------------------------------------
        # Save document metadata
        # ------------------------------------------

        document = Document(
            project_id=project_id,
            uploaded_by=current_user.id,
            filename=file.filename,
            file_type=file.content_type,
            file_size=len(file_bytes),
            storage_path=storage_path,
            file_hash=file_hash,
            status="processing",
        )

        document = (
            self.document_repository.create(
                document,
            )
        )

        self.db.commit()

        self.db.refresh(
            document,
        )

        # ------------------------------------------
        # Process document
        # ------------------------------------------

        self.document_pipeline.process(
            document.storage_path,
            document_id=document.id,
            project_id=document.project_id,
            organization_id=project.organization_id,
        )

        # ------------------------------------------
        # Mark processing complete
        # ------------------------------------------

        document.status = "processed"

        self.document_repository.update(
            document,
        )

        self.db.commit()

        self.db.refresh(
            document,
        )

        return DocumentResponse.model_validate(
            document,
        )

    def download_document(
        self,
        *,
        document_id: int,
        current_user: User,
    ) -> FileResponse:
        """
        Download a document.
        """

        document = (
            self.document_repository.get_active_by_id(
                document_id,
            )
        )

        if document is None:
            raise LookupError(
                "Document not found."
            )

        project = (
            self.project_repository.get_active_by_id(
                document.project_id,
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
                "You are not allowed to access this document."
            )

        return FileResponse(
            path=document.storage_path,
            filename=document.filename,
            media_type=document.file_type,
        )

    def delete_document(
        self,
        *,
        document_id: int,
        current_user: User,
    ) -> None:
        """
        Soft delete a document.
        """

        document = (
            self.document_repository.get_active_by_id(
                document_id,
            )
        )

        if document is None:
            raise LookupError(
                "Document not found."
            )

        project = (
            self.project_repository.get_active_by_id(
                document.project_id,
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
                "You are not allowed to delete this document."
            )

        # Delete physical file.
        self.storage.delete(
            document.storage_path,
        )

        # Soft delete database record.
        self.document_repository.soft_delete(
            document,
        )

        self.db.commit()