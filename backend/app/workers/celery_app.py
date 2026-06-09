from celery import Celery

from app.core.config import settings

celery_app = Celery(
    "fleetly",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=["app.workers.tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Europe/Bucharest",
    enable_utc=True,
    beat_schedule={
        "check-document-expiries-daily": {
            "task": "check_document_expiries",
            "schedule": 86400,
        },
        "check-license-expiries-daily": {
            "task": "check_license_expiries",
            "schedule": 86400,
        },
        "check-maintenance-overdue-daily": {
            "task": "check_maintenance_overdue",
            "schedule": 86400,
        },
    },
)
