"""
Integrare Sentry pentru error tracking în producție.
Activat numai dacă SENTRY_DSN este setat în .env
"""

import logging

import structlog

logger = structlog.get_logger("fleetly.sentry")


def init_sentry(dsn: str, environment: str) -> None:
    if not dsn:
        return

    try:
        import sentry_sdk
        from sentry_sdk.integrations.fastapi import FastApiIntegration
        from sentry_sdk.integrations.sqlalchemy import SqlalchemyIntegration
        from sentry_sdk.integrations.celery import CeleryIntegration

        sentry_sdk.init(
            dsn=dsn,
            environment=environment,
            integrations=[
                FastApiIntegration(),
                SqlalchemyIntegration(),
                CeleryIntegration(),
            ],
            traces_sample_rate=0.1 if environment == "production" else 0.0,
            send_default_pii=False,  # GDPR: nu trimite date personale
            before_send=_before_send,
        )
        logger.info("sentry.initialized", environment=environment)
    except ImportError:
        logger.warning("sentry.not_installed", hint="pip install sentry-sdk")


def _before_send(event: dict, hint: dict) -> dict | None:
    """Filtrează evenimentele înainte de a fi trimise la Sentry."""
    # Nu trimitem erori 4xx (sunt erori de client, nu de server)
    if "exc_info" in hint:
        exc_type, exc_value, _ = hint["exc_info"]
        if hasattr(exc_value, "status_code") and exc_value.status_code < 500:
            return None
    return event
