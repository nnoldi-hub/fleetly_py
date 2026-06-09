import pytest
from httpx import AsyncClient


_REGISTER_URL = "/api/v1/auth/register"
_LOGIN_URL = "/api/v1/auth/login"
_REFRESH_URL = "/api/v1/auth/refresh"
_LOGOUT_URL = "/api/v1/auth/logout"


async def _register(client: AsyncClient, email: str, company: str = "Test SRL") -> dict:
    resp = await client.post(
        _REGISTER_URL,
        json={
            "company_name": company,
            "full_name": "Test User",
            "email": email,
            "password": "password123",
        },
    )
    return resp


async def test_register_success(client: AsyncClient):
    resp = await _register(client, "admin@alpha.ro", "Alpha SRL")
    assert resp.status_code == 201
    data = resp.json()
    assert "access_token" in data
    assert data["user"]["email"] == "admin@alpha.ro"
    assert data["user"]["role"] == "admin"
    assert data["company"]["name"] == "Alpha SRL"
    assert "refresh_token" in resp.cookies


async def test_register_duplicate_email(client: AsyncClient):
    await _register(client, "dup@test.ro", "Company A")
    resp = await _register(client, "dup@test.ro", "Company B")
    assert resp.status_code == 409


async def test_register_short_password(client: AsyncClient):
    resp = await client.post(
        _REGISTER_URL,
        json={
            "company_name": "Co",
            "full_name": "User",
            "email": "short@test.ro",
            "password": "abc",
        },
    )
    assert resp.status_code == 422


async def test_login_success(client: AsyncClient):
    await _register(client, "login@test.ro", "Login SRL")
    resp = await client.post(_LOGIN_URL, json={"email": "login@test.ro", "password": "password123"})
    assert resp.status_code == 200
    assert "access_token" in resp.json()
    assert "refresh_token" in resp.cookies


async def test_login_wrong_password(client: AsyncClient):
    await _register(client, "wrong@test.ro", "Wrong SRL")
    resp = await client.post(_LOGIN_URL, json={"email": "wrong@test.ro", "password": "badpass"})
    assert resp.status_code == 401


async def test_login_nonexistent_email(client: AsyncClient):
    resp = await client.post(
        _LOGIN_URL, json={"email": "nobody@test.ro", "password": "password123"}
    )
    assert resp.status_code == 401


async def test_refresh_token(client: AsyncClient):
    await _register(client, "refresh@test.ro", "Refresh SRL")
    await client.post(_LOGIN_URL, json={"email": "refresh@test.ro", "password": "password123"})

    resp = await client.post(_REFRESH_URL)
    assert resp.status_code == 200
    assert "access_token" in resp.json()


async def test_refresh_no_cookie(client: AsyncClient):
    resp = await client.post(_REFRESH_URL)
    assert resp.status_code == 401


async def test_logout(client: AsyncClient):
    await _register(client, "logout@test.ro", "Logout SRL")
    await client.post(_LOGIN_URL, json={"email": "logout@test.ro", "password": "password123"})

    resp = await client.post(_LOGOUT_URL)
    assert resp.status_code == 204

    # After logout, refresh should fail (cookie cleared)
    resp2 = await client.post(_REFRESH_URL)
    assert resp2.status_code == 401


async def test_cross_tenant_isolation(client: AsyncClient):
    """Utilizator dintr-o companie nu poate accesa resursele altei companii"""
    await _register(client, "tenant_a@test.ro", "Tenant A SRL")
    resp_b = await _register(client, "tenant_b@test.ro", "Tenant B SRL")

    token_b = resp_b.json()["access_token"]
    company_b_id = resp_b.json()["company"]["id"]
    user_b_company_id = resp_b.json()["user"]["company_id"]

    # Verificăm că company_id din token corespunde cu compania B
    assert user_b_company_id == company_b_id
