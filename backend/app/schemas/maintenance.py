import uuid
from datetime import date

from pydantic import BaseModel, field_validator

from app.models.maintenance import MaintenanceType


class MaintenanceCreate(BaseModel):
    maintenance_type: MaintenanceType
    description: str | None = None
    performed_date: date
    km_at_maintenance: int
    next_date: date | None = None
    next_km: int | None = None
    cost: float | None = None
    service_name: str | None = None
    notes: str | None = None

    @field_validator("km_at_maintenance")
    @classmethod
    def km_positive(cls, v: int) -> int:
        if v < 0:
            raise ValueError("Kilometrajul nu poate fi negativ")
        return v

    @field_validator("next_km")
    @classmethod
    def next_km_positive(cls, v: int | None) -> int | None:
        if v is not None and v < 0:
            raise ValueError("Kilometrajul viitor nu poate fi negativ")
        return v

    @field_validator("cost")
    @classmethod
    def cost_positive(cls, v: float | None) -> float | None:
        if v is not None and v < 0:
            raise ValueError("Costul nu poate fi negativ")
        return v


class MaintenanceUpdate(BaseModel):
    maintenance_type: MaintenanceType | None = None
    description: str | None = None
    performed_date: date | None = None
    km_at_maintenance: int | None = None
    next_date: date | None = None
    next_km: int | None = None
    cost: float | None = None
    service_name: str | None = None
    notes: str | None = None


class MaintenanceResponse(BaseModel):
    id: uuid.UUID
    vehicle_id: uuid.UUID
    maintenance_type: MaintenanceType
    description: str | None
    performed_date: date
    km_at_maintenance: int
    next_date: date | None
    next_km: int | None
    cost: float | None
    service_name: str | None
    notes: str | None
    # Calculat din context
    overdue: bool = False

    model_config = {"from_attributes": True}


class MaintenanceListResponse(BaseModel):
    items: list[MaintenanceResponse]
    total: int


class NextMaintenanceResponse(BaseModel):
    maintenance_type: MaintenanceType
    last_performed_date: date
    last_km: int
    next_date: date | None
    next_km: int | None
    current_km: int
    km_remaining: int | None   # next_km - current_km (poate fi negativ = depășit)
    days_remaining: int | None  # next_date - today
    overdue_km: bool
    overdue_date: bool
