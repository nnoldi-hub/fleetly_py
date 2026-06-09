import uuid
from datetime import date

from fastapi import APIRouter, Depends, File, Form, Query, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_current_user, require_role
from app.models.incident import IncidentStatus, IncidentType
from app.models.user import User, UserRole
from app.schemas.incident import (
    IncidentListResponse,
    IncidentResponse,
    IncidentUpdate,
)
from app.services.incident_service import IncidentService

router = APIRouter(prefix="/incidents", tags=["incidents"])


def _svc(db: AsyncSession, user: User) -> IncidentService:
    return IncidentService(db, user.company_id)


@router.get("", response_model=IncidentListResponse)
async def list_incidents(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    vehicle_id: uuid.UUID | None = Query(None),
    driver_id: uuid.UUID | None = Query(None),
    status: IncidentStatus | None = Query(None),
    date_from: date | None = Query(None),
    date_to: date | None = Query(None),
    search: str | None = Query(None),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> IncidentListResponse:
    return await _svc(db, user).list_incidents(
        page=page,
        page_size=page_size,
        vehicle_id=vehicle_id,
        driver_id=driver_id,
        status_filter=status,
        date_from=date_from,
        date_to=date_to,
        search=search,
    )


@router.post("", response_model=IncidentResponse, status_code=status.HTTP_201_CREATED)
async def create_incident(
    vehicle_id: uuid.UUID = Form(...),
    driver_id: uuid.UUID | None = Form(None),
    incident_type: IncidentType = Form(...),
    incident_date: date = Form(...),
    description: str = Form(...),
    location: str | None = Form(None),
    estimated_cost: float | None = Form(None),
    file: UploadFile | None = File(None),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role(UserRole.ADMIN, UserRole.MANAGER, UserRole.DRIVER)),
) -> IncidentResponse:
    from app.schemas.incident import IncidentCreate
    data = IncidentCreate(
        vehicle_id=vehicle_id,
        driver_id=driver_id,
        incident_type=incident_type,
        incident_date=incident_date,
        description=description,
        location=location,
        estimated_cost=estimated_cost,
    )
    return await _svc(db, user).create_incident(data, file=file)


@router.get("/{incident_id}", response_model=IncidentResponse)
async def get_incident(
    incident_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> IncidentResponse:
    return await _svc(db, user).get_incident(incident_id)


@router.put("/{incident_id}", response_model=IncidentResponse)
async def update_incident(
    incident_id: uuid.UUID,
    data: IncidentUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role(UserRole.ADMIN, UserRole.MANAGER)),
) -> IncidentResponse:
    return await _svc(db, user).update_incident(incident_id, data)


@router.delete("/{incident_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_incident(
    incident_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role(UserRole.ADMIN, UserRole.MANAGER)),
) -> None:
    await _svc(db, user).delete_incident(incident_id)
