import enum
import uuid
from datetime import date

from sqlalchemy import Date, Enum as SAEnum, ForeignKey, Integer, Numeric, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampMixin


class VehicleStatus(str, enum.Enum):
    ACTIVE = "active"
    IN_REPAIR = "in_repair"
    RETIRED = "retired"


class FuelType(str, enum.Enum):
    GASOLINE = "gasoline"
    DIESEL = "diesel"
    ELECTRIC = "electric"
    HYBRID = "hybrid"
    LPG = "lpg"


class Vehicle(Base, TimestampMixin):
    __tablename__ = "vehicles"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True
    )

    # Identificare
    plate_number: Mapped[str] = mapped_column(String(20), nullable=False)
    vin: Mapped[str | None] = mapped_column(String(17), nullable=True)

    # Detalii vehicul
    make: Mapped[str] = mapped_column(String(100), nullable=False)
    model: Mapped[str] = mapped_column(String(100), nullable=False)
    year: Mapped[int] = mapped_column(Integer, nullable=False)
    color: Mapped[str | None] = mapped_column(String(50), nullable=True)
    fuel_type: Mapped[FuelType] = mapped_column(
        SAEnum(FuelType, name="fueltype"), default=FuelType.DIESEL, nullable=False
    )

    # Stare
    status: Mapped[VehicleStatus] = mapped_column(
        SAEnum(VehicleStatus, name="vehiclestatus"), default=VehicleStatus.ACTIVE, nullable=False
    )
    current_km: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # Date achiziție
    purchase_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    purchase_price: Mapped[float | None] = mapped_column(Numeric(12, 2), nullable=True)

    # Soft delete
    deleted_at: Mapped[date | None] = mapped_column(Date, nullable=True)

    # Relații (adăugate în etapele viitoare)
    company: Mapped["Company"] = relationship("Company")  # noqa: F821
