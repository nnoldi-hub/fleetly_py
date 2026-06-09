import uuid
from datetime import date

from pydantic import BaseModel, field_validator

from app.models.incident import IncidentStatus, IncidentType


class IncidentCreate(BaseModel):
    vehicle_id: uuid.UUID
    driver_id: uuid.UUID | None = None
    incident_type: IncidentType
    incident_date: date
    description: str
    location: str | None = None
    estimated_cost: float | None = None

    @field_validator("description")
    @classmethod
    def not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Descrierea nu poate fi goală")
        return v.strip()

    @field_validator("estimated_cost")
    @classmethod
    def cost_positive(cls, v: float | None) -> float | None:
        if v is not None and v < 0:
            raise ValueError("Costul estimat nu poate fi negativ")
        return v


class IncidentUpdate(BaseModel):
    incident_type: IncidentType | None = None
    status: IncidentStatus | None = None
    incident_date: date | None = None
    description: str | None = None
    location: str | None = None
    estimated_cost: float | None = None
    final_cost: float | None = None
    resolution_notes: str | None = None
    driver_id: uuid.UUID | None = None


class IncidentResponse(BaseModel):
    id: uuid.UUID
    company_id: uuid.UUID
    vehicle_id: uuid.UUID
    driver_id: uuid.UUID | None
    incident_type: IncidentType
    status: IncidentStatus
    incident_date: date
    description: str
    location: str | None
    estimated_cost: float | None
    final_cost: float | None
    resolution_notes: str | None
    file_name: str | None

    model_config = {"from_attributes": True}

    @classmethod
    def from_incident(cls, inc: object) -> "IncidentResponse":
        return cls(
            id=inc.id,  # type: ignore[attr-defined]
            company_id=inc.company_id,  # type: ignore[attr-defined]
            vehicle_id=inc.vehicle_id,  # type: ignore[attr-defined]
            driver_id=inc.driver_id,  # type: ignore[attr-defined]
            incident_type=inc.incident_type,  # type: ignore[attr-defined]
            status=inc.status,  # type: ignore[attr-defined]
            incident_date=inc.incident_date,  # type: ignore[attr-defined]
            description=inc.description,  # type: ignore[attr-defined]
            location=inc.location,  # type: ignore[attr-defined]
            estimated_cost=float(inc.estimated_cost) if inc.estimated_cost is not None else None,  # type: ignore[attr-defined]
            final_cost=float(inc.final_cost) if inc.final_cost is not None else None,  # type: ignore[attr-defined]
            resolution_notes=inc.resolution_notes,  # type: ignore[attr-defined]
            file_name=inc.file_name,  # type: ignore[attr-defined]
        )


class IncidentListResponse(BaseModel):
    items: list[IncidentResponse]
    total: int
    page: int
    page_size: int
    pages: int
