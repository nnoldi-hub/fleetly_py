import uuid
from datetime import date

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.maintenance import Maintenance
from app.models.vehicle import Vehicle
from app.schemas.maintenance import (
    MaintenanceCreate,
    MaintenanceListResponse,
    MaintenanceResponse,
    MaintenanceUpdate,
    NextMaintenanceResponse,
)


class MaintenanceService:
    def __init__(self, db: AsyncSession, company_id: uuid.UUID) -> None:
        self.db = db
        self.company_id = company_id

    async def _get_vehicle(self, vehicle_id: uuid.UUID) -> Vehicle:
        result = await self.db.execute(
            select(Vehicle).where(
                Vehicle.id == vehicle_id,
                Vehicle.company_id == self.company_id,
                Vehicle.deleted_at.is_(None),
            )
        )
        v = result.scalar_one_or_none()
        if not v:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vehicul negăsit")
        return v

    async def _get_or_404(self, vehicle_id: uuid.UUID, record_id: uuid.UUID) -> Maintenance:
        result = await self.db.execute(
            select(Maintenance).where(
                Maintenance.id == record_id,
                Maintenance.vehicle_id == vehicle_id,
                Maintenance.company_id == self.company_id,
            )
        )
        rec = result.scalar_one_or_none()
        if not rec:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Revizie negăsită")
        return rec

    def _to_response(self, rec: Maintenance, current_km: int) -> MaintenanceResponse:
        overdue = bool(
            rec.next_km is not None and current_km > rec.next_km
        ) or bool(
            rec.next_date is not None and rec.next_date < date.today()
        )
        return MaintenanceResponse(
            id=rec.id,
            vehicle_id=rec.vehicle_id,
            maintenance_type=rec.maintenance_type,
            description=rec.description,
            performed_date=rec.performed_date,
            km_at_maintenance=rec.km_at_maintenance,
            next_date=rec.next_date,
            next_km=rec.next_km,
            cost=float(rec.cost) if rec.cost is not None else None,
            service_name=rec.service_name,
            notes=rec.notes,
            overdue=overdue,
        )

    async def list_records(self, vehicle_id: uuid.UUID) -> MaintenanceListResponse:
        vehicle = await self._get_vehicle(vehicle_id)
        result = await self.db.execute(
            select(Maintenance)
            .where(
                Maintenance.vehicle_id == vehicle_id,
                Maintenance.company_id == self.company_id,
            )
            .order_by(Maintenance.performed_date.desc(), Maintenance.km_at_maintenance.desc())
        )
        records = result.scalars().all()
        return MaintenanceListResponse(
            items=[self._to_response(r, vehicle.current_km) for r in records],
            total=len(records),
        )

    async def add_record(self, vehicle_id: uuid.UUID, data: MaintenanceCreate) -> MaintenanceResponse:
        vehicle = await self._get_vehicle(vehicle_id)

        record = Maintenance(
            id=uuid.uuid4(),
            company_id=self.company_id,
            vehicle_id=vehicle_id,
            maintenance_type=data.maintenance_type,
            description=data.description,
            performed_date=data.performed_date,
            km_at_maintenance=data.km_at_maintenance,
            next_date=data.next_date,
            next_km=data.next_km,
            cost=data.cost,
            service_name=data.service_name,
            notes=data.notes,
        )
        self.db.add(record)
        await self.db.flush()
        return self._to_response(record, vehicle.current_km)

    async def update_record(
        self, vehicle_id: uuid.UUID, record_id: uuid.UUID, data: MaintenanceUpdate
    ) -> MaintenanceResponse:
        vehicle = await self._get_vehicle(vehicle_id)
        record = await self._get_or_404(vehicle_id, record_id)

        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(record, field, value)
        await self.db.flush()
        return self._to_response(record, vehicle.current_km)

    async def delete_record(self, vehicle_id: uuid.UUID, record_id: uuid.UUID) -> None:
        await self._get_vehicle(vehicle_id)
        record = await self._get_or_404(vehicle_id, record_id)
        await self.db.delete(record)
        await self.db.flush()

    async def get_next_maintenance(self, vehicle_id: uuid.UUID) -> list[NextMaintenanceResponse]:
        """
        Returnează lista reviziilor viitoare (câte una per tip, cea mai recentă).
        """
        vehicle = await self._get_vehicle(vehicle_id)
        result = await self.db.execute(
            select(Maintenance)
            .where(
                Maintenance.vehicle_id == vehicle_id,
                Maintenance.company_id == self.company_id,
            )
            .order_by(Maintenance.performed_date.desc(), Maintenance.km_at_maintenance.desc())
        )
        all_records = result.scalars().all()

        # Grupăm pe tip — luăm ultima înregistrare per tip
        seen_types: dict = {}
        for rec in all_records:
            if rec.maintenance_type not in seen_types:
                seen_types[rec.maintenance_type] = rec

        today = date.today()
        responses = []
        for rec in seen_types.values():
            if rec.next_km is None and rec.next_date is None:
                continue

            km_remaining = (rec.next_km - vehicle.current_km) if rec.next_km else None
            days_remaining = ((rec.next_date - today).days) if rec.next_date else None

            responses.append(
                NextMaintenanceResponse(
                    maintenance_type=rec.maintenance_type,
                    last_performed_date=rec.performed_date,
                    last_km=rec.km_at_maintenance,
                    next_date=rec.next_date,
                    next_km=rec.next_km,
                    current_km=vehicle.current_km,
                    km_remaining=km_remaining,
                    days_remaining=days_remaining,
                    overdue_km=bool(km_remaining is not None and km_remaining < 0),
                    overdue_date=bool(days_remaining is not None and days_remaining < 0),
                )
            )

        return sorted(responses, key=lambda x: (
            not (x.overdue_km or x.overdue_date),
            x.km_remaining if x.km_remaining is not None else 999999,
        ))
