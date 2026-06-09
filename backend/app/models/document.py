import enum
import uuid

from sqlalchemy import Date, Enum as SAEnum, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import date

from app.core.database import Base
from app.models.base import TimestampMixin


class DocumentType(str, enum.Enum):
    ITP = "itp"
    RCA = "rca"
    CASCO = "casco"
    VIGNETTE = "vignette"
    REGISTRATION = "registration"
    DRIVER_LICENSE = "driver_license"
    MEDICAL = "medical"
    OTHER = "other"


class DocumentEntityType(str, enum.Enum):
    VEHICLE = "vehicle"
    DRIVER = "driver"


class Document(Base, TimestampMixin):
    __tablename__ = "documents"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True
    )

    doc_type: Mapped[DocumentType] = mapped_column(
        SAEnum(DocumentType, name="documenttype"), nullable=False
    )
    entity_type: Mapped[DocumentEntityType] = mapped_column(
        SAEnum(DocumentEntityType, name="documententitytype"), nullable=False
    )

    # FK către vehicul sau șofer (unul din doi va fi NULL)
    vehicle_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("vehicles.id", ondelete="CASCADE"), nullable=True, index=True
    )
    driver_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("drivers.id", ondelete="CASCADE"), nullable=True, index=True
    )

    expiry_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    file_path: Mapped[str | None] = mapped_column(String(500), nullable=True)
    file_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    file_size: Mapped[int | None] = mapped_column(Integer, nullable=True)
    notes: Mapped[str | None] = mapped_column(String(1000), nullable=True)

    # Soft delete
    deleted_at: Mapped[date | None] = mapped_column(Date, nullable=True)
