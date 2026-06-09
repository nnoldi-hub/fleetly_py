from fastapi import APIRouter

from app.api.v1.audit import router as audit_router
from app.api.v1.auth import router as auth_router
from app.api.v1.dashboard import router as dashboard_router
from app.api.v1.documents import router as documents_router
from app.api.v1.drivers import router as drivers_router
from app.api.v1.fuel import router as fuel_router
from app.api.v1.health import router as health_router
from app.api.v1.incidents import router as incidents_router
from app.api.v1.maintenance import router as maintenance_router
from app.api.v1.notifications import router as notifications_router
from app.api.v1.vehicles import router as vehicles_router

api_router = APIRouter()
api_router.include_router(health_router, prefix="/api/v1")
api_router.include_router(auth_router, prefix="/api/v1")
api_router.include_router(vehicles_router, prefix="/api/v1")
api_router.include_router(drivers_router, prefix="/api/v1")
api_router.include_router(documents_router, prefix="/api/v1")
api_router.include_router(notifications_router, prefix="/api/v1")
api_router.include_router(fuel_router, prefix="/api/v1")
api_router.include_router(maintenance_router, prefix="/api/v1")
api_router.include_router(incidents_router, prefix="/api/v1")
api_router.include_router(audit_router, prefix="/api/v1")
api_router.include_router(dashboard_router)

