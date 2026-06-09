from datetime import date, timedelta

import pytest
from httpx import AsyncClient

_REGISTER_URL = "/api/v1/auth/register"
_DRIVERS_URL = "/api/v1/drivers"
_VEHICLES_URL = "/api/v1/vehicles"

_DRIVER_PAYLOAD = {
    "full_name": "Ion Popescu",
    "email": "ion.popescu@test.ro",
    "phone": "0722000000",
    "license_number": "RO123456",
    "license_category": "B",
}


async def _auth_header(client: AsyncClient, email: str, company: str = "Driver SRL") -> dict:
    resp = await client.post(
        _REGISTER_URL,
        json={
            "company_name": company,
            "full_name": "Admin Test",
            "email": email,
            "password": "password123",
        },
    )
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


async def _create_vehicle(client: AsyncClient, headers: dict) -> str:
    resp = await client.post(
        _VEHICLES_URL,
        json={"plate_number": "B 99 DRV", "make": "Dacia", "model": "Logan", "year": 2022},
        headers=headers,
    )
    return resp.json()["id"]


async def test_create_driver(client: AsyncClient):
    headers = await _auth_header(client, "cr_drv@test.ro", "Cr Drv SRL")
    resp = await client.post(_DRIVERS_URL, json=_DRIVER_PAYLOAD, headers=headers)
    assert resp.status_code == 201
    data = resp.json()
    assert data["full_name"] == "Ion Popescu"
    assert data["license_status"] == "ok"


async def test_create_driver_with_cnp(client: AsyncClient):
    headers = await _auth_header(client, "cnp_drv@test.ro", "CNP SRL")
    payload = {**_DRIVER_PAYLOAD, "email": "cnp@test.ro", "cnp": "1900101123456"}
    resp = await client.post(_DRIVERS_URL, json=payload, headers=headers)
    assert resp.status_code == 201
    # CNP nu apare în response (nu e în DriverResponse)
    assert "cnp" not in resp.json()


async def test_invalid_cnp(client: AsyncClient):
    headers = await _auth_header(client, "bad_cnp@test.ro", "Bad CNP SRL")
    resp = await client.post(
        _DRIVERS_URL,
        json={**_DRIVER_PAYLOAD, "email": "x@x.ro", "cnp": "123"},
        headers=headers,
    )
    assert resp.status_code == 422


async def test_list_drivers(client: AsyncClient):
    headers = await _auth_header(client, "list_drv@test.ro", "List Drv SRL")
    await client.post(_DRIVERS_URL, json=_DRIVER_PAYLOAD, headers=headers)
    resp = await client.get(_DRIVERS_URL, headers=headers)
    assert resp.status_code == 200
    assert resp.json()["total"] == 1


async def test_update_driver(client: AsyncClient):
    headers = await _auth_header(client, "upd_drv@test.ro", "Upd Drv SRL")
    create_resp = await client.post(_DRIVERS_URL, json=_DRIVER_PAYLOAD, headers=headers)
    driver_id = create_resp.json()["id"]

    resp = await client.put(
        f"{_DRIVERS_URL}/{driver_id}",
        json={"phone": "0733111222"},
        headers=headers,
    )
    assert resp.status_code == 200
    assert resp.json()["phone"] == "0733111222"


async def test_delete_driver(client: AsyncClient):
    headers = await _auth_header(client, "del_drv@test.ro", "Del Drv SRL")
    create_resp = await client.post(_DRIVERS_URL, json=_DRIVER_PAYLOAD, headers=headers)
    driver_id = create_resp.json()["id"]

    resp = await client.delete(f"{_DRIVERS_URL}/{driver_id}", headers=headers)
    assert resp.status_code == 204

    list_resp = await client.get(_DRIVERS_URL, headers=headers)
    assert list_resp.json()["total"] == 0


async def test_license_expiry_status_expired(client: AsyncClient):
    headers = await _auth_header(client, "exp_drv@test.ro", "Exp Drv SRL")
    yesterday = (date.today() - timedelta(days=1)).isoformat()
    resp = await client.post(
        _DRIVERS_URL,
        json={**_DRIVER_PAYLOAD, "email": "exp@test.ro", "license_expiry": yesterday},
        headers=headers,
    )
    assert resp.status_code == 201
    assert resp.json()["license_status"] == "expired"


async def test_license_expiry_status_expiring_soon(client: AsyncClient):
    headers = await _auth_header(client, "soon_drv@test.ro", "Soon Drv SRL")
    soon = (date.today() + timedelta(days=10)).isoformat()
    resp = await client.post(
        _DRIVERS_URL,
        json={**_DRIVER_PAYLOAD, "email": "soon@test.ro", "license_expiry": soon},
        headers=headers,
    )
    assert resp.status_code == 201
    assert resp.json()["license_status"] == "expiring_soon"


async def test_assign_vehicle(client: AsyncClient):
    headers = await _auth_header(client, "assign_drv@test.ro", "Assign Drv SRL")
    vehicle_id = await _create_vehicle(client, headers)

    resp = await client.post(
        _DRIVERS_URL,
        json={**_DRIVER_PAYLOAD, "email": "asgn@test.ro", "assigned_vehicle_id": vehicle_id},
        headers=headers,
    )
    assert resp.status_code == 201
    assert resp.json()["assigned_vehicle_id"] == vehicle_id


async def test_cross_tenant_driver_access(client: AsyncClient):
    headers_a = await _auth_header(client, "ct_a_drv@test.ro", "CT A SRL")
    headers_b = await _auth_header(client, "ct_b_drv@test.ro", "CT B SRL")

    create_resp = await client.post(_DRIVERS_URL, json=_DRIVER_PAYLOAD, headers=headers_a)
    driver_id = create_resp.json()["id"]

    resp = await client.get(f"{_DRIVERS_URL}/{driver_id}", headers=headers_b)
    assert resp.status_code == 404


async def test_expiring_only_filter(client: AsyncClient):
    headers = await _auth_header(client, "filter_drv@test.ro", "Filter Drv SRL")
    soon = (date.today() + timedelta(days=5)).isoformat()
    far = (date.today() + timedelta(days=365)).isoformat()

    await client.post(
        _DRIVERS_URL,
        json={**_DRIVER_PAYLOAD, "email": "s1@test.ro", "license_expiry": soon},
        headers=headers,
    )
    await client.post(
        _DRIVERS_URL,
        json={**_DRIVER_PAYLOAD, "email": "s2@test.ro", "license_expiry": far},
        headers=headers,
    )

    resp = await client.get(f"{_DRIVERS_URL}?expiring_only=true", headers=headers)
    assert resp.json()["total"] == 1
