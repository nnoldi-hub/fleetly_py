import enum
import uuid
from datetime import date

from sqlalchemy import Date, Enum as SAEnum, ForeignKey, LargeBinary, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampMixin


class LicenseCategory(str, enum.Enum):
    A = "A"
    A1 = "A1"
    A2 = "A2"
    B = "B"
    BE = "BE"
    C = "C"
    CE = "CE"
    D = "D"
    DE = "DE"


class Driver(Base, TimestampMixin):
    __tablename__ = "drivers"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Date personale
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(30), nullable=True)

    # CNP criptat (Fernet)
    cnp_encrypted: Mapped[bytes | None] = mapped_column(LargeBinary, nullable=True)

    # Permis de conducere
    license_number: Mapped[str | None] = mapped_column(String(50), nullable=True)
    license_category: Mapped[LicenseCategory | None] = mapped_column(
        SAEnum(LicenseCategory, name="licensecategory"), nullable=True
    )
    license_expiry: Mapped[date | None] = mapped_column(Date, nullable=True)

    # Vehicul alocat
    assigned_vehicle_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("vehicles.id", ondelete="SET NULL"),
        nullable=True,
    )

    # Soft delete
    deleted_at: Mapped[date | None] = mapped_column(Date, nullable=True)

    company: Mapped["Company"] = relationship("Company")  # noqa: F821
    assigned_vehicle: Mapped["Vehicle | None"] = relationship("Vehicle")  # noqa: F821
