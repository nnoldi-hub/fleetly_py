import uuid

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_current_user, require_role
from app.models.user import User, UserRole
from app.schemas.driver import DriverCreate, DriverListResponse, DriverResponse, DriverUpdate
from app.services.driver_service import DriverService

router = APIRouter(prefix="/drivers", tags=["drivers"])


def _svc(db: AsyncSession, user: User) -> DriverService:
    return DriverService(db, user.company_id)


@router.get("", response_model=DriverListResponse)
async def list_drivers(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: str | None = Query(None),
    expiring_only: bool = Query(False),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> DriverListResponse:
    return await _svc(db, user).list_drivers(
        page=page,
        page_size=page_size,
        search=search,
        expiring_only=expiring_only,
    )


@router.post("", response_model=DriverResponse, status_code=status.HTTP_201_CREATED)
async def create_driver(
    data: DriverCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role(UserRole.ADMIN, UserRole.MANAGER)),
) -> DriverResponse:
    return await _svc(db, user).create_driver(data)


@router.get("/{driver_id}", response_model=DriverResponse)
async def get_driver(
    driver_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> DriverResponse:
    return await _svc(db, user).get_driver(driver_id)


@router.put("/{driver_id}", response_model=DriverResponse)
async def update_driver(
    driver_id: uuid.UUID,
    data: DriverUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role(UserRole.ADMIN, UserRole.MANAGER)),
) -> DriverResponse:
    return await _svc(db, user).update_driver(driver_id, data)


@router.delete("/{driver_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_driver(
    driver_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role(UserRole.ADMIN, UserRole.MANAGER)),
) -> None:
    await _svc(db, user).delete_driver(driver_id)


@router.get("/{driver_id}/cnp", response_model=dict)
async def get_driver_cnp(
    driver_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role(UserRole.ADMIN)),
) -> dict:
    """Returnează CNP-ul decriptat — numai pentru admin."""
    cnp = await _svc(db, user).get_cnp(driver_id)
    return {"cnp": cnp}
