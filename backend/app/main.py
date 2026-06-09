from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.api.v1.router import api_router
from app.core.audit_middleware import AuditLogMiddleware
from app.core.config import settings
from app.core.limiter import limiter
from app.core.logging import setup_logging
from app.core.redis_client import close_redis
from app.core.security_headers import SecurityHeadersMiddleware
from app.core.sentry import init_sentry


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging(debug=settings.DEBUG)
    init_sentry(dsn=settings.SENTRY_DSN, environment=settings.APP_ENV)
    yield
    await close_redis()


app = FastAPI(
    title="Fleetly API",
    version="0.1.0",
    description="Fleet Management SaaS — API Documentation",
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
    lifespan=lifespan,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Security headers
app.add_middleware(SecurityHeadersMiddleware)

# Audit logging pentru operații mutative
app.add_middleware(AuditLogMiddleware)

# CORS — strict: numai domeniul frontend-ului
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Accept"],
    expose_headers=["Content-Disposition"],
)

app.include_router(api_router)
