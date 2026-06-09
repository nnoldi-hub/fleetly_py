"""
Task Celery: verificare zilnică a expirărilor de documente și permise.
Trimite notificări la 30, 14, 7 și 1 zile înainte de expirare.
"""

import asyncio
from datetime import date, timedelta

import structlog

from app.workers.celery_app import celery_app

logger = structlog.get_logger("fleetly.tasks")

THRESHOLDS = [30, 14, 7, 1]  # zile înainte de expirare


@celery_app.task(name="check_document_expiries")
def check_document_expiries() -> dict:
    return asyncio.run(_check_document_expiries_async())


@celery_app.task(name="check_license_expiries")
def check_license_expiries() -> dict:
    return asyncio.run(_check_license_expiries_async())


async def _check_document_expiries_async() -> dict:
    from sqlalchemy import select
    from app.core.database import AsyncSessionLocal
    from app.models.document import Document
    from app.models.notification import Notification, NotificationType
    from app.models.user import User
    from app.services.email_service import send_email

    today = date.today()
    created = 0

    async with AsyncSessionLocal() as db:
        for days_ahead in THRESHOLDS:
            target_date = today + timedelta(days=days_ahead)
            result = await db.execute(
                select(Document).where(
                    Document.expiry_date == target_date,
                    Document.deleted_at.is_(None),
                )
            )
            for doc in result.scalars().all():
                label = doc.doc_type.value.upper()
                title = (
                    f"{label} expiră MÂINE"
                    if days_ahead == 1
                    else f"{label} expiră în {days_ahead} zile"
                )
                msg = (
                    f"Documentul <b>{label}</b> expiră "
                    f"{'mâine' if days_ahead == 1 else f'în {days_ahead} zile'} "
                    f"({target_date.strftime('%d.%m.%Y')})."
                )
                db.add(
                    Notification(
                        company_id=doc.company_id,
                        notif_type=NotificationType.DOCUMENT_EXPIRY,
                        title=title,
                        message=msg,
                        document_id=doc.id,
                    )
                )
                created += 1
                admins = (
                    await db.execute(
                        select(User).where(
                            User.company_id == doc.company_id,
                            User.is_active == True,  # noqa: E712
                            User.role.in_(["admin", "manager"]),
                        )
                    )
                ).scalars().all()
                for admin in admins:
                    if admin.email:
                        await send_email(admin.email, f"[Fleetly] {title}", title, msg)

        await db.commit()

    logger.info("task.document_expiries", created=created)
    return {"notifications_created": created}


async def _check_license_expiries_async() -> dict:
    from sqlalchemy import select
    from app.core.database import AsyncSessionLocal
    from app.models.driver import Driver
    from app.models.notification import Notification, NotificationType
    from app.models.user import User
    from app.services.email_service import send_email

    today = date.today()
    created = 0

    async with AsyncSessionLocal() as db:
        for days_ahead in THRESHOLDS:
            target_date = today + timedelta(days=days_ahead)
            result = await db.execute(
                select(Driver).where(
                    Driver.license_expiry == target_date,
                    Driver.deleted_at.is_(None),
                )
            )
            for driver in result.scalars().all():
                title = (
                    f"Permisul lui {driver.full_name} expiră MÂINE"
                    if days_ahead == 1
                    else f"Permisul lui {driver.full_name} expiră în {days_ahead} zile"
                )
                msg = (
                    f"Permisul șoferului <b>{driver.full_name}</b> expiră "
                    f"{'mâine' if days_ahead == 1 else f'în {days_ahead} zile'} "
                    f"({target_date.strftime('%d.%m.%Y')})."
                )
                db.add(
                    Notification(
                        company_id=driver.company_id,
                        notif_type=NotificationType.LICENSE_EXPIRY,
                        title=title,
                        message=msg,
                        driver_id=driver.id,
                    )
                )
                created += 1
                admins = (
                    await db.execute(
                        select(User).where(
                            User.company_id == driver.company_id,
                            User.is_active == True,  # noqa: E712
                            User.role.in_(["admin", "manager"]),
                        )
                    )
                ).scalars().all()
                for admin in admins:
                    if admin.email:
                        await send_email(admin.email, f"[Fleetly] {title}", title, msg)

        await db.commit()

    logger.info("task.license_expiries", created=created)
    return {"notifications_created": created}
