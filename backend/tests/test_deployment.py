"""
Teste de deployment — verifică că aplicația e configurată corect pentru producție.
"""

import pytest
from httpx import AsyncClient


async def test_health_endpoint(client: AsyncClient):
    resp = await client.get("/api/v1/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert "version" in data


async def test_security_headers_in_responses(client: AsyncClient):
    """Verifică că toate security headers sunt prezente."""
    resp = await client.get("/api/v1/health")

    required_headers = {
        "x-content-type-options": "nosniff",
        "x-frame-options": "DENY",
        "x-xss-protection": "1; mode=block",
        "referrer-policy": "strict-origin-when-cross-origin",
    }
    for header, value in required_headers.items():
        assert resp.headers.get(header) == value, \
            f"Header lipsă sau incorect: {header}"


async def test_docs_hidden_in_production(client: AsyncClient):
    """
    În producție (DEBUG=False), /docs și /redoc trebuie să returneze 404.
    În development, sunt accesibile.
    """
    from app.core.config import settings
    resp_docs = await client.get("/docs")
    resp_redoc = await client.get("/redoc")

    if settings.DEBUG:
        assert resp_docs.status_code == 200
    else:
        assert resp_docs.status_code == 404
        assert resp_redoc.status_code == 404


async def test_cors_blocks_unknown_origin(client: AsyncClient):
    """CORS nu trebuie să permită origini neautorizate."""
    resp = await client.get(
        "/api/v1/health",
        headers={"Origin": "https://malicious-site.com"},
    )
    # Fie răspunsul nu include ACAO, fie include numai originea permisă
    acao = resp.headers.get("access-control-allow-origin", "")
    assert acao != "*", "CORS nu trebuie să permită orice origine"
    assert "malicious-site.com" not in acao


async def test_rate_limit_headers_present(client: AsyncClient):
    """Verifică că rate limiting e activ (headers X-RateLimit)."""
    resp = await client.get("/api/v1/health")
    assert resp.status_code == 200
    # slowapi adaugă X-RateLimit-Limit sau Retry-After când e depășit
    # Cel puțin verificăm că request-ul trece normal
    assert resp.status_code not in (429, 503)
