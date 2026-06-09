from datetime import date, timedelta

import pytest
from httpx import AsyncClient

_REGISTER_URL = "/api/v1/auth/register"
_VEHICLES_URL = "/api/v1/vehicles"


async def _auth_header(client: AsyncClient, email: str, company: str = "Maint SRL") -> dict:
    resp = await client.post(
        _REGISTER_URL,
        json={"company_name": company, "full_name": "Admin", "email": email, "password": "password123"},
    )
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


async def _create_vehicle(client: AsyncClient, headers: dict, km: int = 50000) -> str:
    resp = await client.post(
        _VEHICLES_URL,
        json={"plate_number": "B 77 MNT", "make": "Dacia", "model": "Logan",
              "year": 2022, "current_km": km},
        headers=headers,
    )
    return resp.json()["id"]


def _maint_url(vehicle_id: str) -> str:
    return f"/api/v1/vehicles/{vehicle_id}/maintenance"


async def test_add_maintenance(client: AsyncClient):
    headers = await _auth_header(client, "add_mnt@test.ro", "Add Mnt SRL")
    vid = await _create_vehicle(client, headers)

    resp = await client.post(
        _maint_url(vid),
        json={
            "maintenance_type": "oil_change",
            "performed_date": date.today().isoformat(),
            "km_at_maintenance": 50000,
            "next_km": 60000,
            "cost": 350.0,
            "service_name": "Auto Service SRL",
        },
        headers=headers,
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["maintenance_type"] == "oil_change"
    assert data["next_km"] == 60000
    assert data["overdue"] is False


async def test_overdue_by_km(client: AsyncClient):
    headers = await _auth_header(client, "ovr_mnt@test.ro", "Ovr Mnt SRL")
    vid = await _create_vehicle(client, headers, km=65000)

    resp = await client.post(
        _maint_url(vid),
        json={
            "maintenance_type": "oil_change",
            "performed_date": (date.today() - timedelta(days=30)).isoformat(),
            "km_at_maintenance": 50000,
            "next_km": 60000,  # vehiculul e la 65000 → depășit
        },
        headers=headers,
    )
    assert resp.status_code == 201
    assert resp.json()["overdue"] is True


async def test_overdue_by_date(client: AsyncClient):
    headers = await _auth_header(client, "ovr_dt@test.ro", "Ovr Dt SRL")
    vid = await _create_vehicle(client, headers)
    past_next = (date.today() - timedelta(days=5)).isoformat()

    resp = await client.post(
        _maint_url(vid),
        json={
            "maintenance_type": "inspection",
            "performed_date": (date.today() - timedelta(days=365)).isoformat(),
            "km_at_maintenance": 40000,
            "next_date": past_next,
        },
        headers=headers,
    )
    assert resp.status_code == 201
    assert resp.json()["overdue"] is True


async def test_list_maintenance(client: AsyncClient):
    headers = await _auth_header(client, "list_mnt@test.ro", "List Mnt SRL")
    vid = await _create_vehicle(client, headers)

    for mtype in ["oil_change", "tires", "brakes"]:
        await client.post(
            _maint_url(vid),
            json={"maintenance_type": mtype, "performed_date": date.today().isoformat(),
                  "km_at_maintenance": 50000},
            headers=headers,
        )

    resp = await client.get(_maint_url(vid), headers=headers)
    assert resp.status_code == 200
    assert resp.json()["total"] == 3


async def test_next_maintenance(client: AsyncClient):
    headers = await _auth_header(client, "next_mnt@test.ro", "Next Mnt SRL")
    vid = await _create_vehicle(client, headers, km=52000)

    await client.post(
        _maint_url(vid),
        json={
            "maintenance_type": "oil_change",
            "performed_date": date.today().isoformat(),
            "km_at_maintenance": 50000,
            "next_km": 60000,
        },
        headers=headers,
    )

    resp = await client.get(f"{_maint_url(vid)}/next", headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 1
    assert data[0]["km_remaining"] == 8000   # 60000 - 52000
    assert data[0]["overdue_km"] is False


async def test_update_maintenance(client: AsyncClient):
    headers = await _auth_header(client, "upd_mnt@test.ro", "Upd Mnt SRL")
    vid = await _create_vehicle(client, headers)

    create_resp = await client.post(
        _maint_url(vid),
        json={"maintenance_type": "tires", "performed_date": date.today().isoformat(),
              "km_at_maintenance": 50000, "next_km": 90000},
        headers=headers,
    )
    rid = create_resp.json()["id"]

    resp = await client.put(
        f"{_maint_url(vid)}/{rid}",
        json={"service_name": "Vulcanizare Rapid"},
        headers=headers,
    )
    assert resp.status_code == 200
    assert resp.json()["service_name"] == "Vulcanizare Rapid"


async def test_delete_maintenance(client: AsyncClient):
    headers = await _auth_header(client, "del_mnt@test.ro", "Del Mnt SRL")
    vid = await _create_vehicle(client, headers)

    create_resp = await client.post(
        _maint_url(vid),
        json={"maintenance_type": "battery", "performed_date": date.today().isoformat(),
              "km_at_maintenance": 50000},
        headers=headers,
    )
    rid = create_resp.json()["id"]

    resp = await client.delete(f"{_maint_url(vid)}/{rid}", headers=headers)
    assert resp.status_code == 204

    list_resp = await client.get(_maint_url(vid), headers=headers)
    assert list_resp.json()["total"] == 0


async def test_cross_tenant_maintenance(client: AsyncClient):
    headers_a = await _auth_header(client, "ct_ma@test.ro", "CT Mnt A")
    headers_b = await _auth_header(client, "ct_mb@test.ro", "CT Mnt B")
    vid = await _create_vehicle(client, headers_a)

    resp = await client.post(
        _maint_url(vid),
        json={"maintenance_type": "oil_change", "performed_date": date.today().isoformat(),
              "km_at_maintenance": 50000},
        headers=headers_b,
    )
    assert resp.status_code == 404
