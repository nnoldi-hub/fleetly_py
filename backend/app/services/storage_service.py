"""
Serviciu stocare fișiere — local în development, S3 în producție.
Fișierele se salvează în backend/uploads/<company_id>/<filename>
"""

import os
import uuid
from pathlib import Path

from fastapi import UploadFile

UPLOAD_DIR = Path(__file__).parent.parent.parent / "uploads"
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB
ALLOWED_CONTENT_TYPES = {
    "application/pdf",
    "image/jpeg",
    "image/png",
    "image/webp",
}


class StorageService:
    @staticmethod
    async def save(file: UploadFile, company_id: uuid.UUID) -> tuple[str, str, int]:
        """
        Salvează fișierul și returnează (file_path, file_name, file_size).
        file_path este relativ față de UPLOAD_DIR.
        """
        if file.content_type not in ALLOWED_CONTENT_TYPES:
            from fastapi import HTTPException, status
            raise HTTPException(
                status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
                detail=f"Tip fișier neacceptat: {file.content_type}. Acceptăm: PDF, JPG, PNG, WEBP",
            )

        content = await file.read()
        if len(content) > MAX_FILE_SIZE:
            from fastapi import HTTPException, status
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail="Fișierul depășește limita de 10 MB",
            )

        ext = Path(file.filename or "file").suffix.lower() or ".bin"
        safe_filename = f"{uuid.uuid4().hex}{ext}"
        relative_path = str(Path(str(company_id)) / safe_filename)
        abs_path = UPLOAD_DIR / relative_path

        abs_path.parent.mkdir(parents=True, exist_ok=True)
        abs_path.write_bytes(content)

        return relative_path, file.filename or safe_filename, len(content)

    @staticmethod
    def delete(file_path: str) -> None:
        abs_path = UPLOAD_DIR / file_path
        if abs_path.exists():
            abs_path.unlink()

    @staticmethod
    def get_abs_path(file_path: str) -> Path:
        return UPLOAD_DIR / file_path
