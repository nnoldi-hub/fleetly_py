"""
Middleware de audit logging — loghează automat operațiile mutative (POST, PUT, PATCH, DELETE).
"""

import json
import uuid
from typing import Callable

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

import structlog

logger = structlog.get_logger("fleetly.audit")

_MUTATIVE_METHODS = {"POST", "PUT", "PATCH", "DELETE"}

# Rute excluse din audit (nu sunt operații de business)
_EXCLUDED_PATHS = {"/api/v1/health", "/api/v1/auth/refresh", "/api/v1/auth/logout"}


def _extract_resource(path: str) -> tuple[str, str | None]:
    """Extrage tipul resursei și ID-ul din path."""
    parts = [p for p in path.split("/") if p]
    # /api/v1/{resource}/{id}
    if len(parts) >= 3:
        resource = parts[2]
        resource_id = parts[3] if len(parts) > 3 else None
        return resource, resource_id
    return "unknown", None


class AuditLogMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        response = await call_next(request)

        if (
            request.method not in _MUTATIVE_METHODS
            or request.url.path in _EXCLUDED_PATHS
            or response.status_code >= 400
        ):
            return response

        # Extragem user din state (setat de get_current_user dacă e disponibil)
        user = getattr(request.state, "current_user", None)
        if user is None:
            return response

        resource_type, resource_id = _extract_resource(request.url.path)
        ip = request.headers.get("X-Forwarded-For", request.client.host if request.client else None)

        logger.info(
            "audit",
            action=request.method,
            resource_type=resource_type,
            resource_id=resource_id,
            user_id=str(user.id),
            user_email=user.email,
            company_id=str(user.company_id),
            ip=ip,
            status=response.status_code,
        )

        # Scriem async în DB fără a bloca response-ul
        try:
            from app.core.database import AsyncSessionLocal
            from app.models.audit_log import AuditLog

            async with AsyncSessionLocal() as db:
                db.add(
                    AuditLog(
                        id=uuid.uuid4(),
                        company_id=user.company_id,
                        user_id=user.id,
                        user_email=user.email,
                        action=request.method,
                        resource_type=resource_type,
                        resource_id=resource_id,
                        ip_address=ip,
                    )
                )
                await db.commit()
        except Exception as exc:
            logger.warning("audit.write_failed", error=str(exc))

        return response
