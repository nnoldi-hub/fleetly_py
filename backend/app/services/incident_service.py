import math
import uuid
from datetime import date

from fastapi import HTTPException, UploadFile, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.incident import Incident, IncidentStatus
from app.models.vehicle import Vehicle
from app.schemas.incident import (
    IncidentCreate,
    IncidentListResponse,
    IncidentResponse,
    IncidentUpdate,
)
from app.services.storage_service import StorageService


class IncidentService:
    def __init__(self, db: AsyncSession, company_id: uuid.UUID) -> None:
        self.db = db
        self.company_id = company_id

    async def _get_or_404(self, incident_id: uuid.UUID) -> Incident:
        result = await self.db.execute(
            select(Incident).where(
                Incident.id == incident_id,
                Incident.company_id == self.company_id,
            )
        )
        inc = result.scalar_one_or_none()
        if not inc:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Incident negăsit")
        return inc

    async def _validate_vehicle(self, vehicle_id: uuid.UUID) -> None:
        result = await self.db.execute(
            select(Vehicle).where(
                Vehicle.id == vehicle_id,
                Vehicle.company_id == self.company_id,
                Vehicle.deleted_at.is_(None),
            )
        )
        if not result.scalar_one_or_none():
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vehicul negăsit")

    async def list_incidents(
        self,
        page: int = 1,
        page_size: int = 20,
        vehicle_id: uuid.UUID | None = None,
        driver_id: uuid.UUID | None = None,
        status_filter: IncidentStatus | None = None,
        date_from: date | None = None,
        date_to: date | None = None,
        search: str | None = None,
    ) -> IncidentListResponse:
        q = select(Incident).where(Incident.company_id == self.company_id)

        if vehicle_id:
            q = q.where(Incident.vehicle_id == vehicle_id)
        if driver_id:
            q = q.where(Incident.driver_id == driver_id)
        if status_filter:
            q = q.where(Incident.status == status_filter)
        if date_from:
            q = q.where(Incident.incident_date >= date_from)
        if date_to:
            q = q.where(Incident.incident_date <= date_to)
        if search:
            pattern = f"%{search}%"
            q = q.where(
                Incident.description.ilike(pattern)
                | Incident.location.ilike(pattern)
            )

        count_q = select(func.count()).select_from(q.subquery())
        total = (await self.db.execute(count_q)).scalar_one()

        offset = (page - 1) * page_size
        q = q.order_by(Incident.incident_date.desc(), Incident.created_at.desc())
        q = q.offset(offset).limit(page_size)
        incidents = (await self.db.execute(q)).scalars().all()

        return IncidentListResponse(
            items=[IncidentResponse.from_incident(i) for i in incidents],
            total=total,
            page=page,
            page_size=page_size,
            pages=max(1, math.ceil(total / page_size)),
        )

    async def get_incident(self, incident_id: uuid.UUID) -> IncidentResponse:
        inc = await self._get_or_404(incident_id)
        return IncidentResponse.from_incident(inc)

    async def create_incident(
        self, data: IncidentCreate, file: UploadFile | None = None
    ) -> IncidentResponse:
        await self._validate_vehicle(data.vehicle_id)

        file_path = file_name = None
        if file and file.filename:
            file_path, file_name, _ = await StorageService.save(file, self.company_id)

        inc = Incident(
            id=uuid.uuid4(),
            company_id=self.company_id,
            vehicle_id=data.vehicle_id,
            driver_id=data.driver_id,
            incident_type=data.incident_type,
            incident_date=data.incident_date,
            description=data.description,
            location=data.location,
            estimated_cost=data.estimated_cost,
            file_path=file_path,
            file_name=file_name,
        )
        self.db.add(inc)
        await self.db.flush()
        return IncidentResponse.from_incident(inc)

    async def update_incident(
        self, incident_id: uuid.UUID, data: IncidentUpdate
    ) -> IncidentResponse:
        inc = await self._get_or_404(incident_id)
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(inc, field, value)
        await self.db.flush()
        return IncidentResponse.from_incident(inc)

    async def delete_incident(self, incident_id: uuid.UUID) -> None:
        inc = await self._get_or_404(incident_id)
        if inc.file_path:
            StorageService.delete(inc.file_path)
        await self.db.delete(inc)
        await self.db.flush()
