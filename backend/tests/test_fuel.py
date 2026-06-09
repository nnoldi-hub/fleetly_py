from datetime import date, timedelta

import pytest
from httpx import AsyncClient

_REGISTER_URL = "/api/v1/auth/register"
_VEHICLES_URL = "/api/v1/vehicles"


async def _auth_header(client: AsyncClient, email: str, company: str = "Fuel SRL") -> dict:
    resp = await client.post(
        _REGISTER_URL,
        json={"company_name": company, "full_name": "Admin", "email": email, "password": "password123"},
    )
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


async def _create_vehicle(client: AsyncClient, headers: dict) -> str:
    resp = await client.post(
        _VEHICLES_URL,
        json={"plate_number": "B 99 FUE", "make": "Dacia", "model": "Logan", "year": 2022},
        headers=headers,
    )
    return resp.json()["id"]


def _fuel_url(vehicle_id: str) -> str:
    return f"/api/v1/vehicles/{vehicle_id}/fuel"


async def test_add_fuel_entry(client: AsyncClient):
    headers = await _auth_header(client, "add_fuel@test.ro", "Add Fuel SRL")
    vid = await _create_vehicle(client, headers)

    resp = await client.post(
        _fuel_url(vid),
        json={
            "entry_date": date.today().isoformat(),
            "liters": 40.5,
            "cost_per_liter": 7.2,
            "km_at_entry": 10000,
            "fuel_type": "diesel",
        },
        headers=headers,
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["liters"] == 40.5
    assert data["total_cost"] == round(40.5 * 7.2, 2)
    assert data["consumption_per_100km"] is None  # prima intrare — nu are consum calculat


async def test_consumption_calculated(client: AsyncClient):
    headers = await _auth_header(client, "cons_fuel@test.ro", "Cons Fuel SRL")
    vid = await _create_vehicle(client, headers)
    url = _fuel_url(vid)

    await client.post(url, json={"entry_date": date.today().isoformat(), "liters": 40.0,
                                  "cost_per_liter": 7.0, "km_at_entry": 10000}, headers=headers)
    resp = await client.post(url, json={"entry_date": date.today().isoformat(), "liters": 50.0,
                                         "cost_per_liter": 7.0, "km_at_entry": 10500}, headers=headers)
    assert resp.status_code == 201
    # 50L / 500km * 100 = 10.0 l/100km
    assert resp.json()["consumption_per_100km"] == 10.0


async def test_km_must_increase(client: AsyncClient):
    headers = await _auth_header(client, "km_inc@test.ro", "KM Inc SRL")
    vid = await _create_vehicle(client, headers)
    url = _fuel_url(vid)

    await client.post(url, json={"entry_date": date.today().isoformat(), "liters": 40.0,
                                  "cost_per_liter": 7.0, "km_at_entry": 10000}, headers=headers)
    resp = await client.post(url, json={"entry_date": date.today().isoformat(), "liters": 30.0,
                                         "cost_per_liter": 7.0, "km_at_entry": 9000}, headers=headers)
    assert resp.status_code == 422


async def test_list_fuel_entries(client: AsyncClient):
    headers = await _auth_header(client, "list_fuel@test.ro", "List Fuel SRL")
    vid = await _create_vehicle(client, headers)
    url = _fuel_url(vid)

    for km in [10000, 10400, 10900]:
        await client.post(url, json={"entry_date": date.today().isoformat(), "liters": 40.0,
                                      "cost_per_liter": 7.0, "km_at_entry": km}, headers=headers)

    resp = await client.get(url, headers=headers)
    assert resp.status_code == 200
    assert resp.json()["total"] == 3


async def test_delete_entry_recalculates(client: AsyncClient):
    headers = await _auth_header(client, "del_fuel@test.ro", "Del Fuel SRL")
    vid = await _create_vehicle(client, headers)
    url = _fuel_url(vid)

    await client.post(url, json={"entry_date": date.today().isoformat(), "liters": 40.0,
                                  "cost_per_liter": 7.0, "km_at_entry": 10000}, headers=headers)
    r2 = await client.post(url, json={"entry_date": date.today().isoformat(), "liters": 50.0,
                                       "cost_per_liter": 7.0, "km_at_entry": 10500}, headers=headers)
    r3 = await client.post(url, json={"entry_date": date.today().isoformat(), "liters": 45.0,
                                       "cost_per_liter": 7.0, "km_at_entry": 11000}, headers=headers)
    entry2_id = r2.json()["id"]

    await client.delete(f"{url}/{entry2_id}", headers=headers)

    list_resp = await client.get(url, headers=headers)
    assert list_resp.json()["total"] == 2


async def test_fuel_stats(client: AsyncClient):
    headers = await _auth_header(client, "stats_fuel@test.ro", "Stats Fuel SRL")
    vid = await _create_vehicle(client, headers)
    url = _fuel_url(vid)

    for km, liters in [(10000, 40.0), (10400, 50.0), (10850, 45.0)]:
        await client.post(url, json={"entry_date": date.today().isoformat(), "liters": liters,
                                      "cost_per_liter": 7.0, "km_at_entry": km}, headers=headers)

    resp = await client.get(f"{url}/stats", headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_entries"] == 3
    assert data["total_liters"] == 135.0
    assert data["avg_consumption_per_100km"] is not None
    assert len(data["monthly"]) >= 1


async def test_cross_tenant_fuel(client: AsyncClient):
    headers_a = await _auth_header(client, "ct_fa@test.ro", "CT Fuel A")
    headers_b = await _auth_header(client, "ct_fb@test.ro", "CT Fuel B")
    vid = await _create_vehicle(client, headers_a)

    resp = await client.post(
        _fuel_url(vid),
        json={"entry_date": date.today().isoformat(), "liters": 40.0,
              "cost_per_liter": 7.0, "km_at_entry": 10000},
        headers=headers_b,
    )
    assert resp.status_code == 404
