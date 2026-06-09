import enum
import uuid
from datetime import date

from sqlalchemy import Date, Enum as SAEnum, ForeignKey, Integer, Numeric, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import TimestampMixin


class MaintenanceType(str, enum.Enum):
    OIL_CHANGE = "oil_change"
    TIRES = "tires"
    BRAKES = "brakes"
    TIMING_BELT = "timing_belt"
    FILTERS = "filters"
    BATTERY = "battery"
    INSPECTION = "inspection"
    OTHER = "other"


class Maintenance(Base, TimestampMixin):
    __tablename__ = "maintenance_records"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False, index=True
    )
    vehicle_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("vehicles.id", ondelete="CASCADE"),
        nullable=False, index=True
    )

    maintenance_type: Mapped[MaintenanceType] = mapped_column(
        SAEnum(MaintenanceType, name="maintenancetype"), nullable=False
    )
    description: Mapped[str | None] = mapped_column(String(500), nullable=True)

    # Dată și km la momentul reviziei efectuate
    performed_date: Mapped[date] = mapped_column(Date, nullable=False)
    km_at_maintenance: Mapped[int] = mapped_column(Integer, nullable=False)

    # Planificare viitoare
    next_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    next_km: Mapped[int | None] = mapped_column(Integer, nullable=True)

    # Costuri și service
    cost: Mapped[float | None] = mapped_column(Numeric(10, 2), nullable=True)
    service_name: Mapped[str | None] = mapped_column(String(200), nullable=True)
    notes: Mapped[str | None] = mapped_column(String(1000), nullable=True)
