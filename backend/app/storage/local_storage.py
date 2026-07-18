from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile


class LocalStorage:
    """
    Stores uploaded files locally.
    """

    UPLOAD_DIR = Path("uploads")

    def __init__(self):
        self.UPLOAD_DIR.mkdir(
            exist_ok=True,
        )

    def save(
        self,
        file: UploadFile,
    ) -> tuple[str, str]:
        """
        Save uploaded file.

        Returns:
            (stored_filename, storage_path)
        """

        extension = Path(
            file.filename
        ).suffix

        stored_filename = (
            f"{uuid4().hex}{extension}"
        )

        path = (
            self.UPLOAD_DIR
            / stored_filename
        )

        with open(path, "wb") as output:
            output.write(
                file.file.read()
            )

        return (
            stored_filename,
            str(path),
        )

    def delete(
        self,
        storage_path: str,
    ) -> None:
        """
        Delete stored file.
        """

        path = Path(storage_path)

        if path.exists():
            path.unlink()