import uuid
from datetime import date

from pydantic import BaseModel, field_validator

from app.models.document import DocumentEntityType, DocumentType


class DocumentCreate(BaseModel):
    doc_type: DocumentType
    entity_type: DocumentEntityType
    vehicle_id: uuid.UUID | None = None
    driver_id: uuid.UUID | None = None
    expiry_date: date | None = None
    notes: str | None = None

    @field_validator("vehicle_id", "driver_id", mode="before")
    @classmethod
    def check_entity(cls, v: object, info: object) -> object:
        return v

    def model_post_init(self, __context: object) -> None:
        if self.entity_type == DocumentEntityType.VEHICLE and not self.vehicle_id:
            raise ValueError("vehicle_id este obligatoriu pentru documente de vehicul")
        if self.entity_type == DocumentEntityType.DRIVER and not self.driver_id:
            raise ValueError("driver_id este obligatoriu pentru documente de șofer")


class DocumentResponse(BaseModel):
    id: uuid.UUID
    company_id: uuid.UUID
    doc_type: DocumentType
    entity_type: DocumentEntityType
    vehicle_id: uuid.UUID | None
    driver_id: uuid.UUID | None
    expiry_date: date | None
    file_name: str | None
    file_size: int | None
    notes: str | None
    expiry_status: str  # "ok" | "expiring_soon" | "expired" | "no_expiry"

    model_config = {"from_attributes": True}

    @classmethod
    def from_document(cls, doc: object) -> "DocumentResponse":
        from datetime import timedelta
        today = date.today()
        expiry = getattr(doc, "expiry_date", None)

        if expiry is None:
            status = "no_expiry"
        elif expiry < today:
            status = "expired"
        elif expiry <= today + timedelta(days=30):
            status = "expiring_soon"
        else:
            status = "ok"

        return cls(
            id=doc.id,  # type: ignore[attr-defined]
            company_id=doc.company_id,  # type: ignore[attr-defined]
            doc_type=doc.doc_type,  # type: ignore[attr-defined]
            entity_type=doc.entity_type,  # type: ignore[attr-defined]
            vehicle_id=doc.vehicle_id,  # type: ignore[attr-defined]
            driver_id=doc.driver_id,  # type: ignore[attr-defined]
            expiry_date=doc.expiry_date,  # type: ignore[attr-defined]
            file_name=doc.file_name,  # type: ignore[attr-defined]
            file_size=doc.file_size,  # type: ignore[attr-defined]
            notes=doc.notes,  # type: ignore[attr-defined]
            expiry_status=status,
        )


class DocumentListResponse(BaseModel):
    items: list[DocumentResponse]
    total: int
