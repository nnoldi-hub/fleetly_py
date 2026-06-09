import uuid

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_current_user, require_role
from app.models.user import User, UserRole
from app.schemas.fuel import (
    FuelEntryCreate,
    FuelEntryResponse,
    FuelEntryUpdate,
    FuelListResponse,
    FuelStatsResponse,
)
from app.services.fuel_service import FuelService

router = APIRouter(prefix="/vehicles/{vehicle_id}/fuel", tags=["fuel"])


def _svc(db: AsyncSession, user: User) -> FuelService:
    return FuelService(db, user.company_id)


@router.get("", response_model=FuelListResponse)
async def list_fuel_entries(
    vehicle_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> FuelListResponse:
    return await _svc(db, user).list_entries(vehicle_id)


@router.post("", response_model=FuelEntryResponse, status_code=status.HTTP_201_CREATED)
async def add_fuel_entry(
    vehicle_id: uuid.UUID,
    data: FuelEntryCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role(UserRole.ADMIN, UserRole.MANAGER, UserRole.DRIVER)),
) -> FuelEntryResponse:
    return await _svc(db, user).add_entry(vehicle_id, data)


@router.put("/{entry_id}", response_model=FuelEntryResponse)
async def update_fuel_entry(
    vehicle_id: uuid.UUID,
    entry_id: uuid.UUID,
    data: FuelEntryUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role(UserRole.ADMIN, UserRole.MANAGER)),
) -> FuelEntryResponse:
    return await _svc(db, user).update_entry(vehicle_id, entry_id, data)


@router.delete("/{entry_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_fuel_entry(
    vehicle_id: uuid.UUID,
    entry_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role(UserRole.ADMIN, UserRole.MANAGER)),
) -> None:
    await _svc(db, user).delete_entry(vehicle_id, entry_id)


@router.get("/stats", response_model=FuelStatsResponse)
async def get_fuel_stats(
    vehicle_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> FuelStatsResponse:
    return await _svc(db, user).get_stats(vehicle_id)
