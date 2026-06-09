import uuid
from datetime import date

from fastapi import HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.document import Document, DocumentEntityType
from app.models.driver import Driver
from app.models.vehicle import Vehicle
from app.schemas.document import DocumentCreate, DocumentListResponse, DocumentResponse
from app.services.storage_service import StorageService


class DocumentService:
    def __init__(self, db: AsyncSession, company_id: uuid.UUID) -> None:
        self.db = db
        self.company_id = company_id

    async def _validate_entity(self, data: DocumentCreate) -> None:
        if data.entity_type == DocumentEntityType.VEHICLE and data.vehicle_id:
            result = await self.db.execute(
                select(Vehicle).where(
                    Vehicle.id == data.vehicle_id,
                    Vehicle.company_id == self.company_id,
                    Vehicle.deleted_at.is_(None),
                )
            )
            if not result.scalar_one_or_none():
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vehicul negăsit")

        if data.entity_type == DocumentEntityType.DRIVER and data.driver_id:
            result = await self.db.execute(
                select(Driver).where(
                    Driver.id == data.driver_id,
                    Driver.company_id == self.company_id,
                    Driver.deleted_at.is_(None),
                )
            )
            if not result.scalar_one_or_none():
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Șofer negăsit")

    async def list_documents(
        self,
        vehicle_id: uuid.UUID | None = None,
        driver_id: uuid.UUID | None = None,
    ) -> DocumentListResponse:
        q = select(Document).where(
            Document.company_id == self.company_id,
            Document.deleted_at.is_(None),
        )
        if vehicle_id:
            q = q.where(Document.vehicle_id == vehicle_id)
        if driver_id:
            q = q.where(Document.driver_id == driver_id)

        q = q.order_by(Document.expiry_date.asc().nulls_last(), Document.created_at.desc())
        result = await self.db.execute(q)
        docs = result.scalars().all()

        items = [DocumentResponse.from_document(d) for d in docs]
        return DocumentListResponse(items=items, total=len(items))

    async def create_document(
        self, data: DocumentCreate, file: UploadFile | None = None
    ) -> DocumentResponse:
        await self._validate_entity(data)

        file_path = file_name = None
        file_size = None
        if file and file.filename:
            file_path, file_name, file_size = await StorageService.save(file, self.company_id)

        doc = Document(
            company_id=self.company_id,
            doc_type=data.doc_type,
            entity_type=data.entity_type,
            vehicle_id=data.vehicle_id,
            driver_id=data.driver_id,
            expiry_date=data.expiry_date,
            notes=data.notes,
            file_path=file_path,
            file_name=file_name,
            file_size=file_size,
        )
        self.db.add(doc)
        await self.db.flush()
        return DocumentResponse.from_document(doc)

    async def delete_document(self, doc_id: uuid.UUID) -> None:
        result = await self.db.execute(
            select(Document).where(
                Document.id == doc_id,
                Document.company_id == self.company_id,
                Document.deleted_at.is_(None),
            )
        )
        doc = result.scalar_one_or_none()
        if not doc:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document negăsit")

        if doc.file_path:
            StorageService.delete(doc.file_path)

        doc.deleted_at = date.today()
        await self.db.flush()
