import uuid
from collections import defaultdict
from datetime import date

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.fuel_entry import FuelEntry
from app.models.vehicle import Vehicle
from app.schemas.fuel import (
    FuelEntryCreate,
    FuelEntryResponse,
    FuelEntryUpdate,
    FuelListResponse,
    FuelStatsResponse,
    MonthlyStats,
)


class FuelService:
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
        vehicle = result.scalar_one_or_none()
        if not vehicle:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vehicul negăsit")
        return vehicle

    async def _get_entry_or_404(self, vehicle_id: uuid.UUID, entry_id: uuid.UUID) -> FuelEntry:
        result = await self.db.execute(
            select(FuelEntry).where(
                FuelEntry.id == entry_id,
                FuelEntry.vehicle_id == vehicle_id,
                FuelEntry.company_id == self.company_id,
            )
        )
        entry = result.scalar_one_or_none()
        if not entry:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Înregistrare negăsită")
        return entry

    async def _get_entries_ordered(self, vehicle_id: uuid.UUID) -> list[FuelEntry]:
        result = await self.db.execute(
            select(FuelEntry)
            .where(
                FuelEntry.vehicle_id == vehicle_id,
                FuelEntry.company_id == self.company_id,
            )
            .order_by(FuelEntry.km_at_entry.asc(), FuelEntry.entry_date.asc())
        )
        return list(result.scalars().all())

    async def _recalculate_consumption(self, vehicle_id: uuid.UUID) -> None:
        """Recalculează consumul l/100km pentru toate înregistrările unui vehicul."""
        entries = await self._get_entries_ordered(vehicle_id)
        for i, entry in enumerate(entries):
            if i == 0:
                entry.consumption_per_100km = None
            else:
                prev = entries[i - 1]
                km_diff = entry.km_at_entry - prev.km_at_entry
                if km_diff > 0:
                    entry.consumption_per_100km = round(
                        (float(entry.liters) / km_diff) * 100, 2
                    )
                else:
                    entry.consumption_per_100km = None
        await self.db.flush()

    async def list_entries(self, vehicle_id: uuid.UUID) -> FuelListResponse:
        await self._get_vehicle(vehicle_id)
        result = await self.db.execute(
            select(FuelEntry)
            .where(
                FuelEntry.vehicle_id == vehicle_id,
                FuelEntry.company_id == self.company_id,
            )
            .order_by(FuelEntry.entry_date.desc(), FuelEntry.km_at_entry.desc())
        )
        entries = list(result.scalars().all())
        return FuelListResponse(
            items=[FuelEntryResponse.model_validate(e) for e in entries],
            total=len(entries),
        )

    async def add_entry(self, vehicle_id: uuid.UUID, data: FuelEntryCreate) -> FuelEntryResponse:
        vehicle = await self._get_vehicle(vehicle_id)

        # Validare km față de ultima înregistrare
        entries = await self._get_entries_ordered(vehicle_id)
        if entries and data.km_at_entry <= entries[-1].km_at_entry:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Kilometrajul ({data.km_at_entry}) trebuie să fie mai mare decât "
                       f"ultima înregistrare ({entries[-1].km_at_entry} km)",
            )

        entry = FuelEntry(
            id=uuid.uuid4(),
            company_id=self.company_id,
            vehicle_id=vehicle_id,
            entry_date=data.entry_date,
            liters=data.liters,
            cost_per_liter=data.cost_per_liter,
            total_cost=data.total_cost,
            km_at_entry=data.km_at_entry,
            fuel_type=data.fuel_type,
            station=data.station,
            notes=data.notes,
        )
        self.db.add(entry)
        await self.db.flush()

        # Actualizare kilometraj vehicul
        if data.km_at_entry > vehicle.current_km:
            vehicle.current_km = data.km_at_entry
            await self.db.flush()

        await self._recalculate_consumption(vehicle_id)
        await self.db.refresh(entry)
        return FuelEntryResponse.model_validate(entry)

    async def update_entry(
        self, vehicle_id: uuid.UUID, entry_id: uuid.UUID, data: FuelEntryUpdate
    ) -> FuelEntryResponse:
        await self._get_vehicle(vehicle_id)
        entry = await self._get_entry_or_404(vehicle_id, entry_id)

        updates = data.model_dump(exclude_unset=True)
        if "liters" in updates and "cost_per_liter" in updates:
            updates["total_cost"] = round(updates["liters"] * updates["cost_per_liter"], 2)
        elif "liters" in updates:
            updates["total_cost"] = round(updates["liters"] * float(entry.cost_per_liter), 2)
        elif "cost_per_liter" in updates:
            updates["total_cost"] = round(float(entry.liters) * updates["cost_per_liter"], 2)

        for field, value in updates.items():
            setattr(entry, field, value)
        await self.db.flush()
        await self._recalculate_consumption(vehicle_id)
        await self.db.refresh(entry)
        return FuelEntryResponse.model_validate(entry)

    async def delete_entry(self, vehicle_id: uuid.UUID, entry_id: uuid.UUID) -> None:
        await self._get_vehicle(vehicle_id)
        entry = await self._get_entry_or_404(vehicle_id, entry_id)
        await self.db.delete(entry)
        await self.db.flush()
        await self._recalculate_consumption(vehicle_id)

    async def get_stats(self, vehicle_id: uuid.UUID) -> FuelStatsResponse:
        await self._get_vehicle(vehicle_id)
        entries = await self._get_entries_ordered(vehicle_id)

        if not entries:
            return FuelStatsResponse(
                total_entries=0,
                total_liters=0,
                total_cost=0,
                avg_consumption_per_100km=None,
                current_month_cost=0,
                current_month_liters=0,
                monthly=[],
            )

        total_liters = sum(float(e.liters) for e in entries)
        total_cost = sum(float(e.total_cost) for e in entries)
        consumptions = [float(e.consumption_per_100km) for e in entries if e.consumption_per_100km]
        avg_consumption = round(sum(consumptions) / len(consumptions), 2) if consumptions else None

        today = date.today()
        current_month = f"{today.year}-{today.month:02d}"
        current_month_entries = [
            e for e in entries
            if f"{e.entry_date.year}-{e.entry_date.month:02d}" == current_month
        ]
        current_month_cost = sum(float(e.total_cost) for e in current_month_entries)
        current_month_liters = sum(float(e.liters) for e in current_month_entries)

        # Statistici lunare (ultimele 12 luni)
        monthly_data: dict[str, dict] = defaultdict(lambda: {"liters": 0.0, "cost": 0.0, "consumptions": []})
        for e in entries:
            key = f"{e.entry_date.year}-{e.entry_date.month:02d}"
            monthly_data[key]["liters"] += float(e.liters)
            monthly_data[key]["cost"] += float(e.total_cost)
            if e.consumption_per_100km:
                monthly_data[key]["consumptions"].append(float(e.consumption_per_100km))

        monthly = []
        for month_key in sorted(monthly_data.keys())[-12:]:
            d = monthly_data[month_key]
            cons_list = d["consumptions"]
            monthly.append(
                MonthlyStats(
                    month=month_key,
                    total_liters=round(d["liters"], 2),
                    total_cost=round(d["cost"], 2),
                    avg_consumption=round(sum(cons_list) / len(cons_list), 2) if cons_list else None,
                )
            )

        return FuelStatsResponse(
            total_entries=len(entries),
            total_liters=round(total_liters, 2),
            total_cost=round(total_cost, 2),
            avg_consumption_per_100km=avg_consumption,
            current_month_cost=round(current_month_cost, 2),
            current_month_liters=round(current_month_liters, 2),
            monthly=monthly,
        )
