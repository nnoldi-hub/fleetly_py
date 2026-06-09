import csv
import io
import uuid
from datetime import date

from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response, StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_current_user, require_role
from app.models.company import Company
from app.models.document import Document
from app.models.fuel_entry import FuelEntry
from app.models.incident import Incident
from app.models.maintenance import Maintenance
from app.models.user import User, UserRole
from app.models.vehicle import Vehicle
from app.schemas.document import DocumentResponse
from app.schemas.fuel import FuelEntryResponse, FuelStatsResponse
from app.schemas.incident import IncidentResponse
from app.schemas.maintenance import MaintenanceResponse
from app.services.dashboard_service import get_dashboard_stats
from app.services.fuel_service import FuelService
from app.services.maintenance_service import MaintenanceService
from app.services.pdf_service import generate_fleet_report, generate_vehicle_report

router = APIRouter(tags=["dashboard & reports"])


# ─── Dashboard ──────────────────────────────────────────────────────────────

@router.get("/api/v1/dashboard/stats")
async def dashboard_stats(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> dict:
    return await get_dashboard_stats(db, user.company_id)


# ─── Reports ────────────────────────────────────────────────────────────────

@router.get("/api/v1/reports/vehicles/{vehicle_id}/pdf")
async def vehicle_pdf_report(
    vehicle_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Response:
    # Vehicul
    v_result = await db.execute(
        select(Vehicle).where(
            Vehicle.id == vehicle_id,
            Vehicle.company_id == user.company_id,
            Vehicle.deleted_at.is_(None),
        )
    )
    vehicle = v_result.scalar_one_or_none()
    if not vehicle:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Vehicul negăsit")

    # Fuel stats
    fuel_svc = FuelService(db, user.company_id)
    fuel_stats = await fuel_svc.get_stats(vehicle_id)
    fuel_entries = await fuel_svc.list_entries(vehicle_id)

    # Maintenance
    maint_svc = MaintenanceService(db, user.company_id)
    maint = await maint_svc.list_records(vehicle_id)

    # Documents
    docs_result = await db.execute(
        select(Document).where(
            Document.vehicle_id == vehicle_id,
            Document.deleted_at.is_(None),
        )
    )
    docs = docs_result.scalars().all()

    # Incidents
    inc_result = await db.execute(
        select(Incident).where(
            Incident.vehicle_id == vehicle_id,
            Incident.company_id == user.company_id,
        )
    )
    incidents = inc_result.scalars().all()

    vehicle_data = {
        "plate_number": vehicle.plate_number,
        "make": vehicle.make,
        "model": vehicle.model,
        "year": vehicle.year,
        "fuel_type": vehicle.fuel_type.value,
        "current_km": vehicle.current_km,
        "status": vehicle.status.value,
        "fuel_stats": fuel_stats.model_dump(),
        "fuel_entries": [e.model_dump() for e in fuel_entries.items],
        "maintenance": [m.model_dump() for m in maint.items],
        "documents": [DocumentResponse.from_document(d).model_dump() for d in docs],
        "incidents": [IncidentResponse.from_incident(i).model_dump() for i in incidents],
    }

    pdf_bytes = generate_vehicle_report(vehicle_data)
    filename = f"fleetly_{vehicle.plate_number.replace(' ', '_')}.pdf"

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/api/v1/reports/fleet/pdf")
async def fleet_pdf_report(
    period_from: date | None = Query(None),
    period_to: date | None = Query(None),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role(UserRole.ADMIN, UserRole.MANAGER)),
) -> Response:
    # Company name
    company_result = await db.execute(
        select(Company).where(Company.id == user.company_id)
    )
    company = company_result.scalar_one()

    # Stats
    stats = await get_dashboard_stats(db, user.company_id)

    # Vehicles + fuel costs
    vehicles_result = await db.execute(
        select(Vehicle).where(
            Vehicle.company_id == user.company_id,
            Vehicle.deleted_at.is_(None),
        ).order_by(Vehicle.plate_number)
    )
    vehicles = vehicles_result.scalars().all()

    vehicles_data = []
    for v in vehicles:
        fuel_q = select(FuelEntry).where(FuelEntry.vehicle_id == v.id)
        if period_from:
            fuel_q = fuel_q.where(FuelEntry.entry_date >= period_from)
        if period_to:
            fuel_q = fuel_q.where(FuelEntry.entry_date <= period_to)
        fuel_result = await db.execute(fuel_q)
        fuel_cost = sum(float(e.total_cost) for e in fuel_result.scalars().all())

        vehicles_data.append({
            "plate_number": v.plate_number,
            "make": v.make,
            "model": v.model,
            "year": v.year,
            "current_km": v.current_km,
            "status": v.status.value,
            "fuel_cost": round(fuel_cost, 2),
        })

    fleet_data = {
        "company_name": company.name,
        "period_from": period_from.strftime("%d.%m.%Y") if period_from else None,
        "period_to": period_to.strftime("%d.%m.%Y") if period_to else None,
        "stats": stats,
        "vehicles": vehicles_data,
    }

    pdf_bytes = generate_fleet_report(fleet_data)

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="fleetly_raport_flota.pdf"'},
    )


@router.get("/api/v1/reports/vehicles/{vehicle_id}/fuel/csv")
async def fuel_csv_export(
    vehicle_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> StreamingResponse:
    result = await db.execute(
        select(Vehicle).where(
            Vehicle.id == vehicle_id,
            Vehicle.company_id == user.company_id,
            Vehicle.deleted_at.is_(None),
        )
    )
    vehicle = result.scalar_one_or_none()
    if not vehicle:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Vehicul negăsit")

    entries_result = await db.execute(
        select(FuelEntry)
        .where(FuelEntry.vehicle_id == vehicle_id, FuelEntry.company_id == user.company_id)
        .order_by(FuelEntry.entry_date.asc())
    )
    entries = entries_result.scalars().all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "Data", "Km la alimentare", "Litri", "Pret/litru (RON)",
        "Total (RON)", "Tip combustibil", "Statie", "Consum (L/100km)", "Note"
    ])
    for e in entries:
        writer.writerow([
            e.entry_date.isoformat(),
            e.km_at_entry,
            float(e.liters),
            float(e.cost_per_liter),
            float(e.total_cost),
            e.fuel_type,
            e.station or "",
            float(e.consumption_per_100km) if e.consumption_per_100km else "",
            e.notes or "",
        ])

    output.seek(0)
    filename = f"alimentari_{vehicle.plate_number.replace(' ', '_')}.csv"
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
