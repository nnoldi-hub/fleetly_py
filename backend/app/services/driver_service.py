import math
import uuid
from datetime import date

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.driver import Driver
from app.models.vehicle import Vehicle
from app.schemas.driver import DriverCreate, DriverListResponse, DriverResponse, DriverUpdate
from app.utils.crypto import decrypt_cnp, encrypt_cnp


class DriverService:
    def __init__(self, db: AsyncSession, company_id: uuid.UUID) -> None:
        self.db = db
        self.company_id = company_id

    async def _get_or_404(self, driver_id: uuid.UUID) -> Driver:
        result = await self.db.execute(
            select(Driver).where(
                Driver.id == driver_id,
                Driver.company_id == self.company_id,
                Driver.deleted_at.is_(None),
            )
        )
        driver = result.scalar_one_or_none()
        if not driver:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Șofer negăsit")
        return driver

    async def _validate_vehicle(self, vehicle_id: uuid.UUID | None) -> None:
        if vehicle_id is None:
            return
        result = await self.db.execute(
            select(Vehicle).where(
                Vehicle.id == vehicle_id,
                Vehicle.company_id == self.company_id,
                Vehicle.deleted_at.is_(None),
            )
        )
        if not result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Vehiculul alocat nu există în flota companiei",
            )

    async def list_drivers(
        self,
        page: int = 1,
        page_size: int = 20,
        search: str | None = None,
        expiring_only: bool = False,
    ) -> DriverListResponse:
        q = select(Driver).where(
            Driver.company_id == self.company_id,
            Driver.deleted_at.is_(None),
        )

        if search:
            pattern = f"%{search}%"
            q = q.where(
                Driver.full_name.ilike(pattern) | Driver.email.ilike(pattern)
            )

        if expiring_only:
            from datetime import timedelta
            threshold = date.today() + timedelta(days=30)
            q = q.where(
                Driver.license_expiry.isnot(None),
                Driver.license_expiry <= threshold,
            )

        count_q = select(func.count()).select_from(q.subquery())
        total = (await self.db.execute(count_q)).scalar_one()

        offset = (page - 1) * page_size
        q = q.order_by(Driver.full_name).offset(offset).limit(page_size)
        drivers = (await self.db.execute(q)).scalars().all()

        return DriverListResponse(
            items=[DriverResponse.from_driver(d) for d in drivers],
            total=total,
            page=page,
            page_size=page_size,
            pages=max(1, math.ceil(total / page_size)),
        )

    async def get_driver(self, driver_id: uuid.UUID) -> DriverResponse:
        driver = await self._get_or_404(driver_id)
        return DriverResponse.from_driver(driver)

    async def create_driver(self, data: DriverCreate) -> DriverResponse:
        await self._validate_vehicle(data.assigned_vehicle_id)

        cnp_enc = encrypt_cnp(data.cnp) if data.cnp else None

        driver = Driver(
            id=uuid.uuid4(),
            company_id=self.company_id,
            full_name=data.full_name,
            email=data.email,
            phone=data.phone,
            cnp_encrypted=cnp_enc,
            license_number=data.license_number,
            license_category=data.license_category,
            license_expiry=data.license_expiry,
            assigned_vehicle_id=data.assigned_vehicle_id,
        )
        self.db.add(driver)
        await self.db.flush()
        return DriverResponse.from_driver(driver)

    async def update_driver(self, driver_id: uuid.UUID, data: DriverUpdate) -> DriverResponse:
        driver = await self._get_or_404(driver_id)
        updates = data.model_dump(exclude_unset=True)

        if "assigned_vehicle_id" in updates:
            await self._validate_vehicle(updates["assigned_vehicle_id"])

        if "cnp" in updates:
            cnp_val = updates.pop("cnp")
            driver.cnp_encrypted = encrypt_cnp(cnp_val) if cnp_val else None
        
        for field, value in updates.items():
            setattr(driver, field, value)

        await self.db.flush()
        return DriverResponse.from_driver(driver)

    async def delete_driver(self, driver_id: uuid.UUID) -> None:
        driver = await self._get_or_404(driver_id)
        driver.deleted_at = date.today()
        await self.db.flush()

    async def get_cnp(self, driver_id: uuid.UUID) -> str | None:
        """Returnează CNP-ul decriptat — doar pentru roluri autorizate."""
        driver = await self._get_or_404(driver_id)
        if driver.cnp_encrypted is None:
            return None
        return decrypt_cnp(driver.cnp_encrypted)
