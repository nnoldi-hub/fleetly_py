import uuid
from datetime import date, timedelta

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.document import Document
from app.models.driver import Driver
from app.models.fuel_entry import FuelEntry
from app.models.incident import Incident, IncidentStatus
from app.models.maintenance import Maintenance
from app.models.vehicle import Vehicle, VehicleStatus


async def get_dashboard_stats(db: AsyncSession, company_id: uuid.UUID) -> dict:
    today = date.today()
    month_start = today.replace(day=1)

    # Vehicule active
    active_vehicles = (
        await db.execute(
            select(func.count()).where(
                Vehicle.company_id == company_id,
                Vehicle.status == VehicleStatus.ACTIVE,
                Vehicle.deleted_at.is_(None),
            )
        )
    ).scalar_one()

    # Total vehicule
    total_vehicles = (
        await db.execute(
            select(func.count()).where(
                Vehicle.company_id == company_id,
                Vehicle.deleted_at.is_(None),
            )
        )
    ).scalar_one()

    # Documente expirate
    expired_docs = (
        await db.execute(
            select(func.count()).where(
                Document.company_id == company_id,
                Document.expiry_date < today,
                Document.deleted_at.is_(None),
            )
        )
    ).scalar_one()

    # Documente ce expiră în 30 zile
    expiring_docs = (
        await db.execute(
            select(func.count()).where(
                Document.company_id == company_id,
                Document.expiry_date >= today,
                Document.expiry_date <= today + timedelta(days=30),
                Document.deleted_at.is_(None),
            )
        )
    ).scalar_one()

    # Incidente deschise
    open_incidents = (
        await db.execute(
            select(func.count()).where(
                Incident.company_id == company_id,
                Incident.status != IncidentStatus.RESOLVED,
            )
        )
    ).scalar_one()

    # Cost alimentări luna curentă
    fuel_cost_month = (
        await db.execute(
            select(func.coalesce(func.sum(FuelEntry.total_cost), 0)).where(
                FuelEntry.company_id == company_id,
                FuelEntry.entry_date >= month_start,
            )
        )
    ).scalar_one()

    # Cost revizii luna curentă
    maintenance_cost_month = (
        await db.execute(
            select(func.coalesce(func.sum(Maintenance.cost), 0)).where(
                Maintenance.company_id == company_id,
                Maintenance.performed_date >= month_start,
            )
        )
    ).scalar_one()

    # Șoferi cu permis expirat sau care expiră în 30 zile
    drivers_expiring = (
        await db.execute(
            select(func.count()).where(
                Driver.company_id == company_id,
                Driver.license_expiry.isnot(None),
                Driver.license_expiry <= today + timedelta(days=30),
                Driver.deleted_at.is_(None),
            )
        )
    ).scalar_one()

    # Costuri lunare (ultimele 6 luni) — combustibil
    monthly_fuel: list[dict] = []
    for i in range(5, -1, -1):
        d = today.replace(day=1) - timedelta(days=i * 28)
        month_label = f"{d.year}-{d.month:02d}"
        m_start = date(d.year, d.month, 1)
        if d.month == 12:
            m_end = date(d.year + 1, 1, 1) - timedelta(days=1)
        else:
            m_end = date(d.year, d.month + 1, 1) - timedelta(days=1)

        cost = (
            await db.execute(
                select(func.coalesce(func.sum(FuelEntry.total_cost), 0)).where(
                    FuelEntry.company_id == company_id,
                    FuelEntry.entry_date >= m_start,
                    FuelEntry.entry_date <= m_end,
                )
            )
        ).scalar_one()
        monthly_fuel.append({"month": month_label, "fuel_cost": round(float(cost), 2)})

    return {
        "vehicles": {
            "total": total_vehicles,
            "active": active_vehicles,
            "in_repair": total_vehicles - active_vehicles,
        },
        "documents": {
            "expired": expired_docs,
            "expiring_soon": expiring_docs,
        },
        "incidents": {
            "open": open_incidents,
        },
        "costs": {
            "fuel_this_month": round(float(fuel_cost_month), 2),
            "maintenance_this_month": round(float(maintenance_cost_month), 2),
            "total_this_month": round(float(fuel_cost_month) + float(maintenance_cost_month), 2),
        },
        "drivers": {
            "license_expiring_soon": drivers_expiring,
        },
        "monthly_costs": monthly_fuel,
    }
