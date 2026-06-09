import uuid

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_current_user, require_role
from app.models.user import User, UserRole
from app.schemas.maintenance import (
    MaintenanceCreate,
    MaintenanceListResponse,
    MaintenanceResponse,
    MaintenanceUpdate,
    NextMaintenanceResponse,
)
from app.services.maintenance_service import MaintenanceService

router = APIRouter(prefix="/vehicles/{vehicle_id}/maintenance", tags=["maintenance"])


def _svc(db: AsyncSession, user: User) -> MaintenanceService:
    return MaintenanceService(db, user.company_id)


@router.get("", response_model=MaintenanceListResponse)
async def list_maintenance(
    vehicle_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> MaintenanceListResponse:
    return await _svc(db, user).list_records(vehicle_id)


@router.post("", response_model=MaintenanceResponse, status_code=status.HTTP_201_CREATED)
async def add_maintenance(
    vehicle_id: uuid.UUID,
    data: MaintenanceCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role(UserRole.ADMIN, UserRole.MANAGER)),
) -> MaintenanceResponse:
    return await _svc(db, user).add_record(vehicle_id, data)


@router.put("/{record_id}", response_model=MaintenanceResponse)
async def update_maintenance(
    vehicle_id: uuid.UUID,
    record_id: uuid.UUID,
    data: MaintenanceUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role(UserRole.ADMIN, UserRole.MANAGER)),
) -> MaintenanceResponse:
    return await _svc(db, user).update_record(vehicle_id, record_id, data)


@router.delete("/{record_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_maintenance(
    vehicle_id: uuid.UUID,
    record_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role(UserRole.ADMIN, UserRole.MANAGER)),
) -> None:
    await _svc(db, user).delete_record(vehicle_id, record_id)


@router.get("/next", response_model=list[NextMaintenanceResponse])
async def get_next_maintenance(
    vehicle_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[NextMaintenanceResponse]:
    return await _svc(db, user).get_next_maintenance(vehicle_id)
