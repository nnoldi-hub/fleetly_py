import json
import uuid

from fastapi import APIRouter, Depends, File, Form, Query, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_current_user, require_role
from app.models.document import DocumentEntityType, DocumentType
from app.models.user import User, UserRole
from app.schemas.document import DocumentCreate, DocumentListResponse, DocumentResponse
from app.services.document_service import DocumentService

router = APIRouter(prefix="/documents", tags=["documents"])


def _svc(db: AsyncSession, user: User) -> DocumentService:
    return DocumentService(db, user.company_id)


@router.get("", response_model=DocumentListResponse)
async def list_documents(
    vehicle_id: uuid.UUID | None = Query(None),
    driver_id: uuid.UUID | None = Query(None),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> DocumentListResponse:
    return await _svc(db, user).list_documents(vehicle_id=vehicle_id, driver_id=driver_id)


@router.post("", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    doc_type: DocumentType = Form(...),
    entity_type: DocumentEntityType = Form(...),
    vehicle_id: uuid.UUID | None = Form(None),
    driver_id: uuid.UUID | None = Form(None),
    expiry_date: str | None = Form(None),
    notes: str | None = Form(None),
    file: UploadFile | None = File(None),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role(UserRole.ADMIN, UserRole.MANAGER)),
) -> DocumentResponse:
    from datetime import date
    expiry = date.fromisoformat(expiry_date) if expiry_date else None

    data = DocumentCreate(
        doc_type=doc_type,
        entity_type=entity_type,
        vehicle_id=vehicle_id,
        driver_id=driver_id,
        expiry_date=expiry,
        notes=notes,
    )
    return await _svc(db, user).create_document(data, file=file)


@router.delete("/{doc_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document(
    doc_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role(UserRole.ADMIN, UserRole.MANAGER)),
) -> None:
    await _svc(db, user).delete_document(doc_id)


@router.get("/{doc_id}/download")
async def download_document(
    doc_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> FileResponse:
    from fastapi import HTTPException
    from sqlalchemy import select
    from app.models.document import Document
    from app.services.storage_service import StorageService

    result = await db.execute(
        select(Document).where(
            Document.id == doc_id,
            Document.company_id == user.company_id,
            Document.deleted_at.is_(None),
        )
    )
    doc = result.scalar_one_or_none()
    if not doc or not doc.file_path:
        raise HTTPException(status_code=404, detail="Fișier negăsit")

    abs_path = StorageService.get_abs_path(doc.file_path)
    if not abs_path.exists():
        raise HTTPException(status_code=404, detail="Fișierul nu mai există pe disc")

    return FileResponse(
        path=str(abs_path),
        filename=doc.file_name or "document",
        media_type="application/octet-stream",
    )
