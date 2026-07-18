from fastapi import (
    APIRouter,
    Depends,
    File,
    UploadFile,
    status,
)
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.database.models.user import User
from app.database.session import get_db
from app.documents.schemas import DocumentResponse
from app.documents.service import DocumentService


router = APIRouter(
    prefix="/documents",
    tags=["Documents"],
)


@router.get(
    "",
    response_model=list[DocumentResponse],
)
def list_documents(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    List all active documents
    belonging to a project.
    """

    service = DocumentService(db)

    return service.list_documents(
        project_id=project_id,
        current_user=current_user,
    )


@router.post(
    "/upload",
    response_model=DocumentResponse,
)
def upload_document(
    project_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Upload a new document.
    """

    service = DocumentService(db)

    return service.upload_document(
        project_id=project_id,
        file=file,
        current_user=current_user,
    )


@router.get(
    "/{document_id}/download",
    response_class=FileResponse,
)
def download_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Download a document.
    """

    service = DocumentService(db)

    return service.download_document(
        document_id=document_id,
        current_user=current_user,
    )


@router.delete(
    "/{document_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Soft delete a document.
    """

    service = DocumentService(db)

    service.delete_document(
        document_id=document_id,
        current_user=current_user,
    )