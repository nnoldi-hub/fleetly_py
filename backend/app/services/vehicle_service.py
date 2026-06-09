import math
import uuid
from datetime import date

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.vehicle import Vehicle, VehicleStatus
from app.schemas.vehicle import VehicleCreate, VehicleListResponse, VehicleResponse, VehicleUpdate


class VehicleService:
    def __init__(self, db: AsyncSession, company_id: uuid.UUID) -> None:
        self.db = db
        self.company_id = company_id

    async def _get_or_404(self, vehicle_id: uuid.UUID) -> Vehicle:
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

    async def _check_plate_unique(
        self, plate_number: str, exclude_id: uuid.UUID | None = None
    ) -> None:
        q = select(Vehicle).where(
            Vehicle.company_id == self.company_id,
            Vehicle.plate_number == plate_number,
            Vehicle.deleted_at.is_(None),
        )
        if exclude_id:
            q = q.where(Vehicle.id != exclude_id)
        result = await self.db.execute(q)
        if result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Numărul de înmatriculare '{plate_number}' există deja în flotă",
            )

    async def list_vehicles(
        self,
        page: int = 1,
        page_size: int = 20,
        status_filter: VehicleStatus | None = None,
        make_filter: str | None = None,
        search: str | None = None,
    ) -> VehicleListResponse:
        q = select(Vehicle).where(
            Vehicle.company_id == self.company_id,
            Vehicle.deleted_at.is_(None),
        )

        if status_filter:
            q = q.where(Vehicle.status == status_filter)
        if make_filter:
            q = q.where(Vehicle.make.ilike(f"%{make_filter}%"))
        if search:
            pattern = f"%{search}%"
            q = q.where(
                Vehicle.plate_number.ilike(pattern) | Vehicle.make.ilike(pattern) | Vehicle.model.ilike(pattern)
            )

        count_q = select(func.count()).select_from(q.subquery())
        total_result = await self.db.execute(count_q)
        total = total_result.scalar_one()

        offset = (page - 1) * page_size
        q = q.order_by(Vehicle.created_at.desc()).offset(offset).limit(page_size)
        result = await self.db.execute(q)
        vehicles = result.scalars().all()

        return VehicleListResponse(
            items=[VehicleResponse.model_validate(v) for v in vehicles],
            total=total,
            page=page,
            page_size=page_size,
            pages=max(1, math.ceil(total / page_size)),
        )

    async def get_vehicle(self, vehicle_id: uuid.UUID) -> VehicleResponse:
        vehicle = await self._get_or_404(vehicle_id)
        return VehicleResponse.model_validate(vehicle)

    async def create_vehicle(self, data: VehicleCreate) -> VehicleResponse:
        await self._check_plate_unique(data.plate_number)

        vehicle = Vehicle(
            id=uuid.uuid4(),
            company_id=self.company_id,
            **data.model_dump(),
        )
        self.db.add(vehicle)
        await self.db.flush()
        return VehicleResponse.model_validate(vehicle)

    async def update_vehicle(
        self, vehicle_id: uuid.UUID, data: VehicleUpdate
    ) -> VehicleResponse:
        vehicle = await self._get_or_404(vehicle_id)

        updates = data.model_dump(exclude_unset=True)
        if "plate_number" in updates:
            await self._check_plate_unique(updates["plate_number"], exclude_id=vehicle_id)

        for field, value in updates.items():
            setattr(vehicle, field, value)

        await self.db.flush()
        return VehicleResponse.model_validate(vehicle)

    async def delete_vehicle(self, vehicle_id: uuid.UUID) -> None:
        vehicle = await self._get_or_404(vehicle_id)
        vehicle.deleted_at = date.today()
        await self.db.flush()
